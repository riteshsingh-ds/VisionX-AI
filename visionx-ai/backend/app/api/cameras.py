import asyncio, base64, os, re
from datetime import datetime, timezone
from urllib.parse import urlparse
import cv2
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session
from app.api.deps import audit, current_user, user_from_token
from app.core.crypto import decrypt, encrypt
from app.database.db import SessionLocal, get_db
from app.models.models import Camera, User
from app.schemas.schemas import CameraIn
from app.services.detection.engine import annotate, get_detector

os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rtsp_transport;tcp|timeout;5000000")
router = APIRouter(prefix="/api", tags=["cameras"])
ALLOWED = {"rtsp", "rtsps", "http", "https"}

def mask(url: str) -> str:
    return re.sub(r"(://[^:/@\s]+):[^@\s]+@", r"\1:***@", url)

def _out(c: Camera):
    # credentials are masked and the encrypted blob is never returned
    return {"id": c.id, "name": c.name, "source_type": c.source_type, "source": "browser camera" if c.source_type == "webcam" else mask(decrypt(c.source_enc)),
            "status": c.status, "last_checked": c.last_checked}

def _own(db, cid, u) -> Camera:
    c = db.get(Camera, cid)
    if not c or c.user_id != u.id: raise HTTPException(404, "Camera not found")
    return c

def _check(body: CameraIn):
    if body.source_type == "stream":
        if urlparse(body.source).scheme not in ALLOWED or not urlparse(body.source).hostname:
            raise HTTPException(422, f"Stream URL must start with one of {sorted(ALLOWED)}://")

@router.post("/cameras", status_code=201)
def add(body: CameraIn, db: Session = Depends(get_db), u: User = Depends(current_user)):
    _check(body)
    c = Camera(user_id=u.id, name=body.name, source_type=body.source_type, source_enc=encrypt(body.source) if body.source_type == "stream" else "")
    db.add(c); db.commit(); audit(db, u.id, "camera_add", f"id={c.id}"); return _out(c)

@router.get("/cameras")
def list_(db: Session = Depends(get_db), u: User = Depends(current_user)):
    return [_out(c) for c in db.query(Camera).filter_by(user_id=u.id).order_by(Camera.id).all()]

@router.put("/cameras/{cid}")
def edit(cid: int, body: CameraIn, db: Session = Depends(get_db), u: User = Depends(current_user)):
    c = _own(db, cid, u); _check(body)
    c.name, c.source_type = body.name, body.source_type
    if body.source_type == "stream" and body.source: c.source_enc = encrypt(body.source)  # empty source = keep existing secret
    c.status = "unknown"; db.commit(); return _out(c)

@router.delete("/cameras/{cid}", status_code=204)
def remove(cid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    c = _own(db, cid, u); db.delete(c); db.commit(); audit(db, u.id, "camera_delete", f"id={cid}")

def _probe(url: str) -> bool:
    cap = cv2.VideoCapture(url)
    try: return bool(cap.isOpened() and cap.read()[0])
    finally: cap.release()

@router.post("/cameras/{cid}/test")
async def test(cid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    c = _own(db, cid, u)
    if c.source_type == "webcam":
        return {"status": "unknown", "detail": "Browser cameras are tested by opening them on the Live Detection page."}
    ok = await run_in_threadpool(_probe, decrypt(c.source_enc))
    c.status, c.last_checked = ("online" if ok else "offline"), datetime.now(timezone.utc); db.commit()
    return {"status": c.status, "detail": "Frame received." if ok else "Could not open the stream or read a frame (check URL, credentials, network)."}

@router.websocket("/ws/camera/{cid}")
async def watch(ws: WebSocket, cid: int, token: str, conf: float = 0.4, track: bool = True):
    """Server-side processing of a registered stream camera. Sends JSON with a base64 JPEG of the ANNOTATED frame."""
    db = SessionLocal()
    try:
        user = user_from_token(db, token); cam = db.get(Camera, cid)
        if not cam or cam.user_id != user.id or cam.source_type != "stream": raise ValueError
        url = decrypt(cam.source_enc)
    except Exception:
        db.close(); await ws.close(code=4401); return
    await ws.accept(); det = get_detector(); await run_in_threadpool(det.reset_tracking)
    cap = None; fails = 0
    try:
        while True:
            if cap is None:
                cap = await run_in_threadpool(cv2.VideoCapture, url)
            ok, frame = await run_in_threadpool(cap.read) if cap.isOpened() else (False, None)
            if not ok:
                fails += 1; cap.release(); cap = None
                cam.status = "offline"; db.commit()
                await ws.send_json({"status": "reconnecting", "attempt": fails})
                if fails >= 5: await ws.send_json({"status": "offline", "detail": "Camera unreachable after 5 attempts."}); break
                await asyncio.sleep(2); continue
            fails = 0; cam.status = "online"
            dets = await run_in_threadpool(det.detect, frame, conf, 0.5, None, track)
            jpg = cv2.imencode(".jpg", annotate(frame, dets), [cv2.IMWRITE_JPEG_QUALITY, 70])[1].tobytes()
            await ws.send_json({"status": "online", "image": base64.b64encode(jpg).decode(), "detections": [d.to_dict() for d in dets]})
            await asyncio.sleep(0.03)
    except WebSocketDisconnect:
        pass
    finally:
        if cap: cap.release()
        db.commit(); db.close()
