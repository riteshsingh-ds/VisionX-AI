"""Training worker: `python -m app.workers.train <job_id>` (spawned as a subprocess by the API)."""
import csv, sys
from datetime import datetime, timezone
from pathlib import Path
from app.core.config import get_settings
from app.database.db import SessionLocal
from app.models.models import AIModel, TrainingJob

def read_series(run_dir: Path) -> list[dict]:
    f = run_dir / "results.csv"
    if not f.exists(): return []
    out = []
    for row in csv.DictReader(f.open()):
        r = {k.strip(): v.strip() for k, v in row.items()}
        g = lambda k: float(r[k]) if r.get(k) not in (None, "") else None
        out.append({"epoch": int(float(r["epoch"])), "box_loss": g("train/box_loss"), "cls_loss": g("train/cls_loss"),
                    "precision": g("metrics/precision(B)"), "recall": g("metrics/recall(B)"), "map50": g("metrics/mAP50(B)"), "map50_95": g("metrics/mAP50-95(B)")})
    return out

def main(job_id: int):
    db = SessionLocal(); job = db.get(TrainingJob, job_id); cfg = get_settings()
    run_root = cfg.data_dir / "runs"
    try:
        job.status = "running"; db.commit()
        from ultralytics import YOLO
        p = job.params
        YOLO(p["base_model"]).train(data=job.data_yaml, epochs=p["epochs"], imgsz=p["imgsz"], batch=p["batch"], project=str(run_root),
                                    name=f"job{job_id}", exist_ok=True, verbose=False, workers=0, plots=False)
        run = run_root / f"job{job_id}"; best = run / "weights" / "best.pt"
        if not best.exists(): raise RuntimeError("Training finished but best.pt is missing")
        series = read_series(run); last = series[-1] if series else {}
        n = db.query(AIModel).count() + 1
        m = AIModel(name=f"trained-job{job_id}", version=f"v{n}", kind="trained", path=str(best), classes=job.dataset_info.get("names", []),
                    metrics={k: last.get(k) for k in ("precision", "recall", "map50", "map50_95")}, created_by=job.user_id)
        db.add(m); db.flush(); job.model_id, job.status = m.id, "done"
    except Exception as e:  # noqa
        job.status, job.error = "failed", str(e)[:500]
    finally:
        job.updated_at = datetime.now(timezone.utc); db.commit(); db.close()

if __name__ == "__main__": main(int(sys.argv[1]))
