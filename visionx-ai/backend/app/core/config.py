import logging, os, secrets
from functools import lru_cache
from pathlib import Path

log = logging.getLogger("visionx")

class Settings:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./visionx.db")
        secret = os.getenv("JWT_SECRET")
        if not secret:
            log.warning("JWT_SECRET not set: using an ephemeral secret (tokens die on restart).")
            secret = secrets.token_urlsafe(48)
        self.jwt_secret = secret
        self.access_minutes = int(os.getenv("ACCESS_MINUTES", "30"))
        self.refresh_days = int(os.getenv("REFRESH_DAYS", "7"))
        self.admin_email = os.getenv("ADMIN_EMAIL")
        self.admin_password = os.getenv("ADMIN_PASSWORD")
        self.cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
        self.yolo_model = os.getenv("YOLO_MODEL", "yolov8n.pt")
        self.max_image_bytes = int(os.getenv("MAX_IMAGE_MB", "10")) * 1024 * 1024
        self.max_video_bytes = int(os.getenv("MAX_VIDEO_MB", "200")) * 1024 * 1024
        self.data_dir = Path(os.getenv("DATA_DIR", "./data")).resolve()
        self.rate_limit_per_min = int(os.getenv("AUTH_RATE_LIMIT", "30"))

@lru_cache
def get_settings() -> Settings:
    return Settings()
