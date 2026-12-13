import subprocess, sys, uuid, json, csv
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session
from app.api.deps import admin_only, audit, current_user
from app.core.config import get_settings
from app.database.db import get_db
from app.models.models import AIModel, TrainingJob, User
from app.services.detection.engine import YoloDetector, set_detector
from app.services.training.dataset import safe_extract, validate
from app.workers.train import read_series

router = APIRouter(prefix="/api", tags=["models"])
BASES = {"yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolo11n.pt", "yolo11s.pt"}
BACKEND_DIR = Path(__file__).resolve().parents[2]

def m_out(m: AIModel):
    return {"id": m.id, "name": m.name, "version": m.version, "kind": m.kind, "classes": m.classes, "metrics": m.metrics, "is_active": m.is_active, "created_at": m.created_at}

def ensure_pretrained(db: Session):
    if not db.query(AIModel).filter_by(kind="pretrained").first():
        w = get_settings().yolo_model
        db.add(AIModel(name=w, version="pretrained", kind="pretrained", path=w, is_active=not db.query(AIModel).filter_by(is_active=True).first())); db.commit()
    act = db.query(AIModel).filter_by(is_active=True).first()
    if act: set_detector(YoloDetector(act.path))

@router.get("/models")
def list_models(db: Session = Depends(get_db), _: User = Depends(current_user)):
    return [m_out(m) for m in db.query(AIModel).order_by(AIModel.id).all()]

@router.post("/models/upload", status_code=201)
async def upload(file: UploadFile = File(...), name: str = Form(..., max_length=120), db: Session = Depends(get_db), u: User = Depends(admin_only)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in {".pt", ".onnx"}: raise HTTPException(415, "Only .pt or .onnx weights are accepted")
    d = get_settings().data_dir / "models"; d.mkdir(parents=True, exist_ok=True); path = d / f"{uuid.uuid4().hex}{ext}"
    size = 0
    with path.open("wb") as f:
        while chunk := await file.read(1 << 20):
            size += len(chunk)
            if size > 300 * 1024 * 1024: f.close(); path.unlink(missing_ok=True); raise HTTPException(413, "Model file too large (max 300 MB)")
            f.write(chunk)
    try:  # validate in an isolated subprocess with a hard timeout
        r = await run_in_threadpool(lambda: subprocess.run([sys.executable, "-m", "app.services.detection.validate_model", str(path)], capture_output=True, text=True, timeout=120, cwd=BACKEND_DIR))
        info = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 and r.stdout.strip() else None
    except Exception: info = None
    if not info or not info.get("names"):
        path.unlink(missing_ok=True); raise HTTPException(422, "Model validation failed: not a loadable YOLO detection model")
    m = AIModel(name=name, version=f"v{db.query(AIModel).count() + 1}", kind="custom", path=str(path), classes=info["names"], created_by=u.id)
    db.add(m); db.commit(); audit(db, u.id, "model_upload", f"id={m.id}"); return m_out(m)

@router.post("/models/{mid}/activate")
def activate(mid: int, db: Session = Depends(get_db), u: User = Depends(admin_only)):
    m = db.get(AIModel, mid)
    if not m: raise HTTPException(404, "Model not found")
    db.query(AIModel).update({AIModel.is_active: False}); m.is_active = True; db.commit()
    set_detector(YoloDetector(m.path)); audit(db, u.id, "model_activate", f"id={mid}")  # loads lazily on next inference
    return m_out(m)

@router.delete("/models/{mid}", status_code=204)
def delete_model(mid: int, db: Session = Depends(get_db), u: User = Depends(admin_only)):
    m = db.get(AIModel, mid)
    if not m or m.kind == "pretrained" or m.is_active: raise HTTPException(409, "Cannot delete pretrained or active models")
    Path(m.path).unlink(missing_ok=True); db.delete(m); db.commit()

# ---- training ---------------------------------------------------------------
def _spawn(job_id: int):
    subprocess.Popen([sys.executable, "-m", "app.workers.train", str(job_id)], cwd=BACKEND_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

@router.post("/training/jobs", status_code=202)
async def start_training(bg: BackgroundTasks, dataset: UploadFile = File(...), epochs: int = Form(10, ge=1, le=300), imgsz: int = Form(640, ge=32, le=1280),
                         batch: int = Form(8, ge=1, le=128), base_model: str = Form("yolov8n.pt"), db: Session = Depends(get_db), u: User = Depends(admin_only)):
    if base_model not in BASES: raise HTTPException(422, f"base_model must be one of {sorted(BASES)}")
    if not (dataset.filename or "").lower().endswith(".zip"): raise HTTPException(415, "Dataset must be a .zip in YOLO format")
    job = TrainingJob(user_id=u.id, params={"epochs": epochs, "imgsz": imgsz, "batch": batch, "base_model": base_model}); db.add(job); db.commit()
    root = get_settings().data_dir / "datasets" / f"job{job.id}"; root.mkdir(parents=True, exist_ok=True); zp = root / "upload.zip"; size = 0
    with zp.open("wb") as f:
        while chunk := await dataset.read(1 << 20):
            size += len(chunk)
            if size > 1024**3: db.delete(job); db.commit(); raise HTTPException(413, "Dataset zip too large (max 1 GB)")
            f.write(chunk)
    try:
        await run_in_threadpool(safe_extract, zp, root / "data"); zp.unlink(missing_ok=True)
        errors, info, yaml_path = await run_in_threadpool(validate, root / "data")
    except Exception as e:
        errors, info, yaml_path = [str(e)], {}, None
    if errors:
        db.delete(job); db.commit(); raise HTTPException(422, {"message": "Dataset validation failed", "errors": errors})
    job.dataset_info, job.data_yaml = info, str(yaml_path); db.commit(); audit(db, u.id, "training_start", f"job={job.id}")
    bg.add_task(_spawn, job.id)
    return {"id": job.id, "status": job.status, "dataset": info}

def _job_out(job: TrainingJob):
    run = get_settings().data_dir / "runs" / f"job{job.id}"; series = read_series(run)
    done = series[-1]["epoch"] + 1 if series else 0
    return {"id": job.id, "status": job.status, "params": job.params, "dataset": job.dataset_info, "error": job.error, "model_id": job.model_id,
            "progress": 1.0 if job.status == "done" else min(0.99, done / job.params["epochs"]), "series": series}

@router.get("/training/jobs")
def jobs(db: Session = Depends(get_db), _: User = Depends(admin_only)):
    return [_job_out(j) for j in db.query(TrainingJob).order_by(TrainingJob.id.desc()).limit(20).all()]

@router.get("/training/jobs/{jid}")
def job(jid: int, db: Session = Depends(get_db), _: User = Depends(admin_only)):
    j = db.get(TrainingJob, jid)
    if not j: raise HTTPException(404, "Job not found")
    return _job_out(j)
