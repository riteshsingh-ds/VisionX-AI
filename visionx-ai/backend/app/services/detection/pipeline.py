"""Shared persistence + video processing used by the API and background jobs."""
import logging, os
from collections import defaultdict
from datetime import datetime, timezone
import cv2
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.models import Alert, AlertRule, DetectionEvent, DetectionSession, RestrictedZone, TrackedObject
from app.services.analytics.counting import LineCounter, RuleMonitor, ZoneMonitor, class_counts
from app.services.detection.engine import Det, annotate, get_detector

log = logging.getLogger("visionx.pipeline")

def zone_dicts(db: Session, user_id: int, w: int, h: int) -> list[dict]:
    """Zones are stored normalized (0..1); scale to the frame's pixel size."""
    rows = db.query(RestrictedZone).filter_by(user_id=user_id, is_active=True).all()
    return [{"id": z.id, "name": z.name, "polygon": [[x * w, y * h] for x, y in z.polygon], "classes": z.classes, "severity": z.severity} for z in rows]

def rule_dicts(db: Session, user_id: int) -> list[dict]:
    return [{"id": r.id, "label": r.label, "min_count": r.min_count, "severity": r.severity} for r in db.query(AlertRule).filter_by(user_id=user_id, is_active=True).all()]

def save_rule_alerts(db, user_id, session_id, frame_index, fired):
    for r in fired:
        db.add(Alert(user_id=user_id, session_id=session_id, kind="count_threshold", severity=r["severity"], frame_index=frame_index,
                     message=f"Count rule: {r['label']} >= {r['min_count']}"))

def save_events(db, session_id, frame_index, dets: list[Det]):
    db.add_all([DetectionEvent(session_id=session_id, frame_index=frame_index, label=d.label, confidence=d.confidence,
                               track_id=d.track_id, x1=d.xyxy[0], y1=d.xyxy[1], x2=d.xyxy[2], y2=d.xyxy[3]) for d in dets])

def save_alerts(db, user_id, session_id, frame_index, intrusions):
    for e in intrusions:
        z, d = e["zone"], e["det"]
        db.add(Alert(user_id=user_id, session_id=session_id, zone_id=z["id"], kind="zone_intrusion", severity=z["severity"],
                     frame_index=frame_index, message=f"{d.label}{' #%d' % d.track_id if d.track_id is not None else ''} entered zone '{z['name']}'"))

def to_h264(path: str) -> bool:
    """OpenCV's mp4v output is not playable in browsers; re-encode to H.264 with a bundled ffmpeg. Returns False if unavailable."""
    import subprocess
    try:
        import imageio_ffmpeg
        tmp = path + ".h264.mp4"
        r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", path, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-movflags", "+faststart", tmp], capture_output=True, timeout=1800)
        if r.returncode == 0 and os.path.exists(tmp): os.replace(tmp, path); return True
    except Exception as e:  # noqa
        log.warning("H.264 transcode skipped: %s", e)
    return False

def process_video(session_id: int, in_path: str, out_path: str):
    """Runs in a background task with its own DB session."""
    db = SessionLocal()
    s = db.get(DetectionSession, session_id)
    cap = None; writer = None
    try:
        p = s.params
        det = get_detector(); det.reset_tracking()
        s.status, s.model_name = "running", det.name; db.commit()
        cap = cv2.VideoCapture(in_path)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps / max(1, p["frame_skip"]), (w, h))
        zones = zone_dicts(db, s.user_id, w, h) if p.get("use_zones", True) else []
        zm = ZoneMonitor(zones); rm = RuleMonitor(rule_dicts(db, s.user_id))
        line = p.get("line"); lc = LineCounter(*line) if line else None
        tracks: dict[int, dict] = {}; per_class_peak: dict[str, int] = defaultdict(int)
        total_dets = 0; idx = 0; processed = 0
        while True:
            ok, frame = cap.read()
            if not ok: break
            if idx % p["frame_skip"] == 0:
                dets = det.detect(frame, p["conf"], p["iou"], p.get("classes"), p["track"])
                total_dets += len(dets); processed += 1
                save_events(db, s.id, idx, dets)
                save_alerts(db, s.user_id, s.id, idx, zm.update(dets))
                save_rule_alerts(db, s.user_id, s.id, idx, rm.update(dets))
                if lc: lc.update(dets)
                for k, v in class_counts(dets).items(): per_class_peak[k] = max(per_class_peak[k], v)
                for d in dets:
                    if d.track_id is None: continue
                    t = tracks.setdefault(d.track_id, {"label": d.label, "first": idx, "last": idx, "max": d.confidence})
                    t["last"], t["max"] = idx, max(t["max"], d.confidence)
                writer.write(annotate(frame, dets, zones, line))
                if processed % 10 == 0:
                    s.progress = idx / total if total else 0.0; db.commit()
            idx += 1
        db.add_all([TrackedObject(session_id=s.id, track_id=k, label=v["label"], first_frame=v["first"], last_frame=v["last"], max_confidence=v["max"]) for k, v in tracks.items()])
        uniq = defaultdict(int)
        for v in tracks.values(): uniq[v["label"]] += 1
        s.summary = {"frames_read": idx, "frames_processed": processed, "total_detections": total_dets,
                     "peak_per_class": dict(per_class_peak), "unique_tracked": dict(uniq),
                     "line_crossing": {"in": lc.in_count, "out": lc.out_count, "by_class": lc.by_class} if lc else None}
        writer.release(); writer = None
        s.summary["browser_playable"] = to_h264(out_path)
        s.output_path, s.status, s.progress = out_path, "done", 1.0
    except Exception as e:  # noqa
        log.exception("video job failed")
        s.status, s.error = "failed", str(e)[:500]
    finally:
        if cap: cap.release()
        if writer: writer.release()
        if os.path.exists(in_path): os.remove(in_path)  # no raw uploads retained by default
        s.finished_at = datetime.now(timezone.utc); db.commit(); db.close()
