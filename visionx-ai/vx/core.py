"""Glue between Streamlit and the tested backend modules. All detection is real (engine.py); nothing is simulated."""
import os, sys, tempfile, threading, time, uuid
from datetime import datetime, timezone
from pathlib import Path
import cv2, numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
for k in ("JWT_SECRET", "ADMIN_EMAIL", "ADMIN_PASSWORD", "DATABASE_URL", "YOLO_MODEL", "CAMERA_KEY"):   # Streamlit secrets -> env
    try:
        if k in st.secrets: os.environ.setdefault(k, str(st.secrets[k]))
    except Exception: pass
def _writable(p: Path) -> bool:
    try: p.mkdir(parents=True, exist_ok=True); (p / ".w").write_text("1"); return True
    except Exception: return False
_data = ROOT / "data" if _writable(ROOT / "data") else Path(tempfile.gettempdir()) / "visionx"
os.environ.setdefault("DATA_DIR", str(_data)); os.environ.setdefault("DATABASE_URL", f"sqlite:///{_data}/visionx.db")

from app.api import admin as admin_api, detect as detect_api, models_api          # noqa: E402
from app.core.security import hash_password, verify_password                      # noqa: E402
from app.core.config import get_settings                                          # noqa: E402
from app.database.db import Base, SessionLocal, engine                            # noqa: E402
from app.models import models as M                                                # noqa: E402
from app.schemas.schemas import RegisterIn                                        # noqa: E402
from app.services.analytics.counting import RuleMonitor, ZoneMonitor, class_counts  # noqa: E402
from app.services.detection.engine import annotate, get_detector                  # noqa: E402
from app.services.detection.pipeline import process_video, rule_dicts, save_alerts, save_events, save_rule_alerts, zone_dicts  # noqa: E402

cfg = get_settings()

@st.cache_resource
def bootstrap() -> bool:
    for sub in ("uploads", "outputs"): (cfg.data_dir / sub).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if cfg.admin_email and cfg.admin_password and not db.query(M.User).filter_by(role="admin").first():
            db.add(M.User(email=cfg.admin_email.lower(), password_hash=hash_password(cfg.admin_password), full_name="Administrator", role="admin")); db.commit()
        models_api.ensure_pretrained(db)
    return True

def user() -> dict | None: return st.session_state.get("user")


def login(email: str, password: str) -> str | None:
    with SessionLocal() as db:
        u = db.query(M.User).filter_by(
            email=email.strip().lower()
        ).first()

        if (
            not u
            or not u.is_active
            or not verify_password(password, u.password_hash)
        ):
            return "Invalid email or password"

        # Save complete user information in Streamlit session
        st.session_state["user"] = {
            "id": u.id,
            "email": u.email,
            "name": u.full_name or "User",
            "full_name": u.full_name or "User",
            "role": u.role,
        }

        return None

def register(email: str, password: str, name: str) -> str | None:
    try: body = RegisterIn(email=email, password=password, full_name=name)
    except Exception: return "Enter a valid email and a password of at least 8 characters"
    with SessionLocal() as db:
        if db.query(M.User).filter_by(email=body.email.lower()).first(): return "Email already registered"
        db.add(M.User(email=body.email.lower(), password_hash=hash_password(password), full_name=name, role="user")); db.commit()
    return login(email, password)

def run_image(uid: int, frame: np.ndarray, conf: float, iou: float, classes: list[str] | None, name="image"):
    det = get_detector(); t0 = time.perf_counter(); dets = det.detect(frame, conf, iou, classes, False); lat = (time.perf_counter() - t0) * 1000
    h, w = frame.shape[:2]
    with SessionLocal() as db:
        zones = zone_dicts(db, uid, w, h)
        s = M.DetectionSession(user_id=uid, source_type="image", source_name=name[:255], status="done", progress=1.0, model_name=det.name, params={"conf": conf, "iou": iou, "classes": classes},
                               finished_at=datetime.now(timezone.utc), summary={"counts": class_counts(dets), "total_detections": len(dets), "latency_ms": round(lat, 1)})
        db.add(s); db.flush(); save_events(db, s.id, 0, dets); save_alerts(db, uid, s.id, 0, ZoneMonitor(zones).update(dets)); save_rule_alerts(db, uid, s.id, 0, RuleMonitor(rule_dicts(db, uid)).update(dets))
        out = annotate(frame, dets, zones); od = cfg.data_dir / "outputs" / str(uid); od.mkdir(parents=True, exist_ok=True); p = od / f"{uuid.uuid4().hex}.jpg"; cv2.imwrite(str(p), out)
        s.output_path = str(p); db.commit(); sid = s.id
    return sid, dets, out, lat

def start_video(uid: int, data: bytes, ext: str, name: str, conf: float, frame_skip: int, track: bool, line: list[float] | None) -> int:
    ip = cfg.data_dir / "uploads" / f"{uuid.uuid4().hex}{ext}"; ip.write_bytes(data)
    cap = cv2.VideoCapture(str(ip)); ok, _ = cap.read(); cap.release()
    if not ok: ip.unlink(missing_ok=True); raise ValueError("File is not a readable video")
    od = cfg.data_dir / "outputs" / str(uid); od.mkdir(parents=True, exist_ok=True); op = od / f"{uuid.uuid4().hex}.mp4"
    with SessionLocal() as db:
        s = M.DetectionSession(user_id=uid, source_type="video", source_name=name[:255], params={"conf": conf, "iou": 0.5, "classes": None, "frame_skip": frame_skip, "track": track, "use_zones": True, "line": line})
        db.add(s); db.commit(); sid = s.id
    threading.Thread(target=process_video, args=(sid, str(ip), str(op)), daemon=True).start()   # never blocks the UI
    return sid

def get_session(sid: int):
    with SessionLocal() as db: return db.get(M.DetectionSession, sid)

class LiveStats:
    """Thread-safe accumulator written by the WebRTC callback thread, read by the UI thread."""
    def __init__(self):
        self.lock = threading.Lock(); self.reset()
    def reset(self):
        self.fps = self.lat = 0.0; self.frames = 0; self.counts: dict = {}; self.uniq: dict[int, str] = {}; self.events: list = []; self.last = time.perf_counter(); self.zm = None; self.rm = None; self.alerts: list = []
    def record(self, dets, lat, w, h, uid):
        with self.lock:
            now = time.perf_counter(); inst = 1 / max(now - self.last, 1e-6); self.last = now; self.fps = inst if not self.fps else .9 * self.fps + .1 * inst; self.lat = lat; self.frames += 1
            self.counts = class_counts(dets)
            for d in dets:
                if d.track_id is not None: self.uniq[d.track_id] = d.label
                if len(self.events) < 5000: self.events.append((self.frames, d))
            if self.zm is None:
                with SessionLocal() as db: self.zm = ZoneMonitor(zone_dicts(db, uid, w, h)); self.rm = RuleMonitor(rule_dicts(db, uid))
            for e in self.zm.update(dets):
                z, d = e["zone"], e["det"]; self.alerts.append((self.frames, "zone_intrusion", z["severity"], f"{d.label}{' #%d' % d.track_id if d.track_id is not None else ''} entered zone '{z['name']}'"))
            for r in self.rm.update(dets): self.alerts.append((self.frames, "count_threshold", r["severity"], f"Count rule: {r['label']} >= {r['min_count']}"))
            return len(self.alerts)

def save_live(uid: int, st_: LiveStats) -> int:
    with SessionLocal() as db, st_.lock:
        s = M.DetectionSession(user_id=uid, source_type="live", source_name="webcam", status="done", progress=1.0, model_name=get_detector().name, finished_at=datetime.now(timezone.utc),
                               summary={"frames_processed": st_.frames, "total_detections": len(st_.events), "unique_tracked": len(st_.uniq)})
        db.add(s); db.flush()
        for fr, d in st_.events: save_events(db, s.id, fr, [d])
        for fr, kind, sev, msg in st_.alerts: db.add(M.Alert(user_id=uid, session_id=s.id, kind=kind, severity=sev, message=msg, frame_index=fr))
        db.commit(); return s.id
