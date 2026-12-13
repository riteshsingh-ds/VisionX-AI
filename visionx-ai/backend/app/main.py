import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import admin, auth, cameras, detect, health, models_api
from app.core.config import get_settings
from app.core.security import hash_password
from app.database.db import Base, SessionLocal, engine
from app.models import models  # noqa: register tables
from app.models.models import User

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    cfg = get_settings()
    for sub in ("uploads", "outputs"): (cfg.data_dir / sub).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    db = SessionLocal()
    if cfg.admin_email and cfg.admin_password and not db.query(User).filter_by(role="admin").first():
        db.add(User(email=cfg.admin_email.lower(), password_hash=hash_password(cfg.admin_password), full_name="Administrator", role="admin")); db.commit()
        logging.info("Initial admin created from environment configuration.")
    models_api.ensure_pretrained(db)
    db.close()
    yield

app = FastAPI(title="VisionX AI", description="Founded & Developed by Ritesh Kumar Singh", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origins, allow_methods=["*"], allow_headers=["*"], allow_credentials=True)
for r in (health.router, auth.router, detect.router, cameras.router, models_api.router, admin.router): app.include_router(r)
