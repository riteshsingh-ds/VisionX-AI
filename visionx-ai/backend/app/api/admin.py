import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.api.deps import admin_only, audit, current_user
from app.core.config import get_settings
from app.database.db import get_db
from app.models.models import (Alert, AppSetting, AuditLog, Camera, DetectionEvent, DetectionSession, TrackedObject, TrainingJob, User)

router = APIRouter(prefix="/api", tags=["admin"])

def dir_size(p: Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.exists() else 0

def get_retention(db: Session) -> int:
    s = db.get(AppSetting, "retention_days"); return int(s.value) if s else 0   # 0 = keep forever

@router.get("/admin/stats")
def stats(db: Session = Depends(get_db), _: User = Depends(admin_only)):
    d = get_settings().data_dir
    return {"users": db.query(User).count(), "active_users": db.query(User).filter_by(is_active=True).count(), "cameras": db.query(Camera).count(),
            "sessions": db.query(DetectionSession).count(), "running_sessions": db.query(DetectionSession).filter(DetectionSession.status.in_(["queued", "running"])).count(),
            "events": db.query(DetectionEvent).count(), "alerts": db.query(Alert).count(),
            "training_jobs_running": db.query(TrainingJob).filter(TrainingJob.status.in_(["queued", "running"])).count(),
            "storage_bytes": {"outputs": dir_size(d / "outputs"), "models": dir_size(d / "models"), "datasets": dir_size(d / "datasets"), "runs": dir_size(d / "runs")},
            "retention_days": get_retention(db)}

@router.get("/admin/logs")
def logs(limit: int = 100, db: Session = Depends(get_db), _: User = Depends(admin_only)):
    return [{"id": a.id, "user_id": a.user_id, "action": a.action, "detail": a.detail, "created_at": a.created_at} for a in db.query(AuditLog).order_by(AuditLog.id.desc()).limit(min(limit, 500)).all()]

@router.put("/admin/settings/retention")
def set_retention(days: int, db: Session = Depends(get_db), u: User = Depends(admin_only)):
    if not 0 <= days <= 3650: raise HTTPException(422, "days must be 0..3650 (0 = keep forever)")
    db.merge(AppSetting(key="retention_days", value=str(days))); db.commit(); audit(db, u.id, "set_retention", str(days)); return {"retention_days": days}

@router.post("/admin/retention/run")
def run_retention(db: Session = Depends(get_db), u: User = Depends(admin_only)):
    days = get_retention(db)
    if days == 0: return {"deleted_sessions": 0, "detail": "Retention is 0 (keep forever)."}
    cutoff = datetime.now(timezone.utc) - timedelta(days=days); n = 0
    for s in db.query(DetectionSession).filter(DetectionSession.created_at < cutoff, DetectionSession.status.in_(["done", "failed"])).all():
        if s.output_path: Path(s.output_path).unlink(missing_ok=True)
        for M in (DetectionEvent, TrackedObject): db.query(M).filter_by(session_id=s.id).delete()
        db.query(Alert).filter_by(session_id=s.id).delete(); db.delete(s); n += 1
    db.commit(); audit(db, u.id, "retention_run", f"deleted={n}"); return {"deleted_sessions": n}

# ---- alert rules + analytics charts (any signed-in user, own data only) ----
from app.models.models import AlertRule
from app.schemas.schemas import RuleIn

@router.post("/rules", status_code=201)
def add_rule(body: RuleIn, db: Session = Depends(get_db), u: User = Depends(current_user)):
    r = AlertRule(user_id=u.id, **body.model_dump()); db.add(r); db.commit(); return {"id": r.id, **body.model_dump()}

@router.get("/rules")
def rules(db: Session = Depends(get_db), u: User = Depends(current_user)):
    return [{"id": r.id, "label": r.label, "min_count": r.min_count, "severity": r.severity} for r in db.query(AlertRule).filter_by(user_id=u.id).all()]

@router.delete("/rules/{rid}", status_code=204)
def del_rule(rid: int, db: Session = Depends(get_db), u: User = Depends(current_user)):
    r = db.get(AlertRule, rid)
    if not r or r.user_id != u.id: raise HTTPException(404, "Rule not found")
    db.delete(r); db.commit()

@router.get("/analytics/charts")
def charts(db: Session = Depends(get_db), u: User = Depends(current_user)):
    ids = [i for (i,) in db.query(DetectionSession.id).filter_by(user_id=u.id).all()]
    if not ids: return {"timeline": [], "confidence": [], "by_source": {}}
    ev = DetectionEvent
    day = func.date(ev.created_at)
    timeline = [{"date": str(d), "count": c} for d, c in db.query(day, func.count()).filter(ev.session_id.in_(ids)).group_by(day).order_by(day).all()]
    bucket = func.cast(ev.confidence * 10, __import__("sqlalchemy").Integer)
    conf = {int(b): c for b, c in db.query(bucket, func.count()).filter(ev.session_id.in_(ids)).group_by(bucket).all()}
    confidence = [{"range": f"{i*10}-{i*10+10}%", "count": conf.get(i, 0) + (conf.get(10, 0) if i == 9 else 0)} for i in range(5, 10)]
    by_source = dict(db.query(DetectionSession.source_type, func.count()).filter_by(user_id=u.id).group_by(DetectionSession.source_type).all())
    return {"timeline": timeline, "confidence": confidence, "by_source": by_source}
