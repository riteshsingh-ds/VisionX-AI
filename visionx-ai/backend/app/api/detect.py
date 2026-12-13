import csv, io, json, time, uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.api.deps import audit, current_user, user_from_token
from app.core.config import get_settings
from app.database.db import SessionLocal, get_db
from app.models.models import Alert, DetectionEvent, DetectionSession, RestrictedZone, TrackedObject, User
from app.schemas.schemas import ZoneIn
from app.services.analytics.counting import RuleMonitor, ZoneMonitor, class_counts
from app.services.detection.engine import annotate, get_detector
from app.services.detection.pipeline import process_video, rule_dicts, save_alerts, save_events, save_rule_alerts, zone_dicts
from app.models.models import RestrictedZone as _RZ

router = APIRouter(prefix="/api", tags=["detection"])
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VID_EXT = {".mp4", ".avi", ".mov", ".mkv", ".webm"}

def _classes(s: str | None):
    return [c.strip() for c in s.split(",") if c.strip()] if s else None

async def _read_limited(f: UploadFile, limit: int) -> bytes:
    data = await f.read(limit + 1)
    if len(data) > limit: raise HTTPException(413, "File too large")
    return data

def _own_session(db: Session, sid: int, u: User) -> DetectionSession:
    s = db.get(DetectionSession, sid)
    if not s or (s.user_id != u.id and u.role != "admin"):
        raise HTTPException(404, "Session not found")  # 404 avoids leaking existence
    return s

def _session_out(s: DetectionSession):
    return {"id": s.id, "source_type": s.source_type, "source_name": s.source_name, "status": s.status, "progress": round(s.progress, 3),
            "error": s.error, "model": s.model_name, "params": s.params, "summary": s.summary, "created_at": s.created_at, "has_output": bool(s.output_path)}

@router.post("/detect/image")
async def detect_image(file: UploadFile = File(...), conf: float = Form(0.4, ge=0.01, le=1), iou: float = Form(0.5, ge=0.01, le=1),
                       classes: str | None = Form(None), db: Session = Depends(get_db), u: User = Depends(current_user)):
    cfg = get_settings()
    if Path(file.filename or "").suffix.lower() not in IMG_EXT: raise HTTPException(415, f"Allowed: {sorted(IMG_EXT)}")
    data = await _read_limited(file, cfg.max_image_bytes)
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)  # content validation, not just extension
    if frame is None: raise HTTPException(400, "File is not a valid image")
    det = get_detector(); cl = _classes(classes)
    t0 = time.perf_counter()
    try:
        dets = await run_in_threadpool(det.detect, frame, conf, iou, cl, False)
    except Exception as e:
        raise HTTPException(503, f"Detection model unavailable: {e}")
    latency = (time.perf_counter() - t0) * 1000
    zones = zone_dicts(db, u.id, frame.shape[1], frame.shape[0])
    s = DetectionSession(user_id=u.id, source_type="image", source_name=(file.filename or "")[:255], status="done", progress=1.0, model_name=det.name,
                         params={"conf": conf, "iou": iou, "classes": cl}, finished_at=datetime.now(timezone.utc),
                         summary={"counts": class_counts(dets), "total_detections": len(dets), "latency_ms": round(latency, 1)})
    db.add(s); db.flush()
    save_events(db, s.id, 0, dets); save_alerts(db, u.id, s.id, 0, ZoneMonitor(zones).update(dets)); save_rule_alerts(db, u.id, s.id, 0, RuleMonitor(rule_dicts(db, u.id)).update(dets))
    out_dir = cfg.data_dir / "outputs" / str(u.id); out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{uuid.uuid4().hex}.jpg"
    cv2.imwrite(str(out), annotate(frame, dets, zones)); s.output_path = str(out)
    db.commit(); audit(db, u.id, "detect_image", f"session={s.id}")
    return {**_session_out(s), "detections": [d.to_dict() for d in dets], "image_size": [frame.shape[1], frame.shape[0]], "annotated_url": f"/api/sessions/{s.id}/output"}

@router.post("/detect/video", status_code=202)
async def detect_video(bg: BackgroundTasks, file: UploadFile = File(...), conf: float = Form(0.4, ge=0.01, le=1), iou: float = Form(0.5, ge=0.01, le=1),
                       classes: str | None = Form(None), frame_skip: int = Form(1, ge=1, le=60), track: bool = Form(True), use_zones: bool = Form(True),
                       line: str | None = Form(None, description="x1,y1,x2,y2 pixels"), db: Session = Depends(get_db), u: User = Depends(current_user)):
    cfg = get_settings()
    ext = Path(file.filename or "").suffix.lower()
    if ext not in VID_EXT: raise HTTPException(415, f"Allowed: {sorted(VID_EXT)}")
    data = await _read_limited(file, cfg.max_video_bytes)
    ln = None
    if line:
        try:
            ln = [float(v) for v in line.split(",")]; assert len(ln) == 4
        except Exception: raise HTTPException(422, "line must be 'x1,y1,x2,y2'")
    up = cfg.data_dir / "uploads"; up.mkdir(parents=True, exist_ok=True)
    in_path = up / f"{uuid.uuid4().hex}{ext}"; in_path.write_bytes(data)
    cap = cv2.VideoCapture(str(in_path)); ok, _ = cap.read(); cap.release()
    if not ok:
        in_path.unlink(missing_ok=True); raise HTTPException(400, "File is not a readable video")
    out_dir = cfg.data_dir / "outputs" / str(u.id); out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{uuid.uuid4().hex}.mp4"
    s = DetectionSession(user_id=u.id, source_type="video", source_name=(file.filename or "")[:255],
                         params={"conf": conf, "iou": iou, "classes": _classes(classes), "frame_skip": frame_skip, "track": track, "use_zones": use_zones, "line": ln})
    db.add(s); db.commit(); audit(db, u.id, "detect_video", f"session={s.id}")
    bg.add_task(process_video, s.id, str(in_path), str(out_path))
    return {"session_id": s.id, "status": "queued", "status_url": f"/api/sessions/{s.id}"}

@router.get("/sessions")
def list_sessions(db: Session = Depends(get_db), u: User = Depends(current_user), limit: int = 50):
    rows = db.query(DetectionSession).filter_by(user_id=u.id).order_by(DetectionSession.id.desc()).limit(min(limit, 200)).all()
    return [_session_out(s) for s in rows]

@router.get("/sessions/{sid}")
def get_session(sid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    return _session_out(_own_session(db, sid, u))

@router.get("/sessions/{sid}/output")
def session_output(sid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    s = _own_session(db, sid, u)
    if not s.output_path or not Path(s.output_path).exists(): raise HTTPException(404, "No output available")
    return FileResponse(s.output_path)

@router.get("/sessions/{sid}/report")
def report(sid: int, format: str = "csv", db: Session = Depends(get_db), u: User = Depends(current_user)):
    s = _own_session(db, sid, u)
    ev = db.query(DetectionEvent).filter_by(session_id=sid).order_by(DetectionEvent.id).all()
    al = db.query(Alert).filter_by(session_id=sid).all()
    if format == "json":
        return {"session": _session_out(s), "alerts": [{"kind": a.kind, "severity": a.severity, "message": a.message, "frame": a.frame_index} for a in al],
                "events": [{"frame": e.frame_index, "label": e.label, "confidence": e.confidence, "track_id": e.track_id, "bbox": [e.x1, e.y1, e.x2, e.y2]} for e in ev]}
    if format == "pdf":
        from app.services.analytics.reports import build_pdf
        return Response(build_pdf(s, ev, al), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=session_{sid}.pdf"})
    if format != "csv": raise HTTPException(422, "format must be csv, json or pdf")
    from app.services.analytics.reports import build_csv
    return Response(build_csv(sid, ev), media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=session_{sid}.csv"})

# ---- zones / alerts / analytics -------------------------------------------------
@router.post("/zones", status_code=201)
def create_zone(body: ZoneIn, db: Session = Depends(get_db), u: User = Depends(current_user)):
    z = RestrictedZone(user_id=u.id, name=body.name, polygon=body.polygon, classes=body.classes, severity=body.severity)
    db.add(z); db.commit(); return {"id": z.id, **body.model_dump()}

@router.get("/zones")
def list_zones(db: Session = Depends(get_db), u: User = Depends(current_user)):
    return [{"id": z.id, "name": z.name, "polygon": z.polygon, "classes": z.classes, "severity": z.severity} for z in db.query(RestrictedZone).filter_by(user_id=u.id, is_active=True).all()]

@router.delete("/zones/{zid}", status_code=204)
def delete_zone(zid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    z = db.get(RestrictedZone, zid)
    if not z or z.user_id != u.id: raise HTTPException(404, "Zone not found")
    db.delete(z); db.commit()

@router.get("/alerts")
def list_alerts(db: Session = Depends(get_db), u: User = Depends(current_user), limit: int = 100):
    rows = db.query(Alert).filter_by(user_id=u.id).order_by(Alert.id.desc()).limit(min(limit, 500)).all()
    return [{"id": a.id, "session_id": a.session_id, "kind": a.kind, "severity": a.severity, "message": a.message, "created_at": a.created_at} for a in rows]

@router.get("/analytics/summary")
def summary(db: Session = Depends(get_db), u: User = Depends(current_user)):
    sids = select(DetectionSession.id).where(DetectionSession.user_id == u.id)
    by_label = dict(db.query(DetectionEvent.label, func.count()).filter(DetectionEvent.session_id.in_(sids)).group_by(DetectionEvent.label).all())
    return {"sessions": db.query(DetectionSession).filter_by(user_id=u.id).count(),
            "total_detections": sum(by_label.values()), "by_class": by_label,
            "unique_tracked_objects": db.query(TrackedObject).filter(TrackedObject.session_id.in_(sids)).count(),
            "alerts": db.query(Alert).filter_by(user_id=u.id).count(),
            "avg_confidence": db.query(func.avg(DetectionEvent.confidence)).filter(DetectionEvent.session_id.in_(sids)).scalar()}

# ---- live webcam over WebSocket -------------------------------------------------
@router.websocket("/ws/live")
async def live(ws: WebSocket, token: str, conf: float = 0.4, iou: float = 0.5, track: bool = True, classes: str | None = None):
    """Browser sends JPEG frames (binary); server replies with JSON detections + MEASURED latency/fps.
    Tokens in query strings can appear in logs; acceptable for dev, prefer a short-lived ticket in production."""
    db = SessionLocal()
    try:
        user = user_from_token(db, token)
    except Exception:
        db.close(); await ws.close(code=4401); return
    await ws.accept()
    det = get_detector(); await run_in_threadpool(det.reset_tracking)
    cl = _classes(classes); zm = None; rm = RuleMonitor(rule_dicts(db, user.id))
    s = DetectionSession(user_id=user.id, source_type="live", source_name="webcam", status="running", model_name=det.name, params={"conf": conf, "iou": iou, "track": track, "classes": cl})
    db.add(s); db.commit()
    seen: dict[int, str] = {}; frames = 0; ema_fps = 0.0; last = time.perf_counter(); total = 0
    try:
        while True:
            data = await ws.receive_bytes()
            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                await ws.send_json({"error": "bad frame"}); continue
            if zm is None: zm = ZoneMonitor(zone_dicts(db, user.id, frame.shape[1], frame.shape[0]))
            t0 = time.perf_counter()
            dets = await run_in_threadpool(det.detect, frame, conf, iou, cl, track)
            lat = (time.perf_counter() - t0) * 1000; now_t = time.perf_counter()
            inst = 1 / max(now_t - last, 1e-6); last = now_t; ema_fps = inst if ema_fps == 0 else 0.9 * ema_fps + 0.1 * inst
            frames += 1; total += len(dets)
            for d in dets:
                if d.track_id is not None: seen[d.track_id] = d.label
            save_events(db, s.id, frames, dets); save_alerts(db, user.id, s.id, frames, zm.update(dets)); save_rule_alerts(db, user.id, s.id, frames, rm.update(dets)); db.commit()
            await ws.send_json({"frame": frames, "detections": [d.to_dict() for d in dets], "counts": class_counts(dets),
                                "unique_tracked": len(seen), "latency_ms": round(lat, 1), "fps_measured": round(ema_fps, 1), "image_size": [frame.shape[1], frame.shape[0]]})
    except WebSocketDisconnect:
        pass
    finally:
        s.status, s.progress, s.finished_at = "done", 1.0, datetime.now(timezone.utc)
        s.summary = {"frames_processed": frames, "total_detections": total, "unique_tracked": dict(Counter(seen.values()))}
        db.commit(); db.close()
