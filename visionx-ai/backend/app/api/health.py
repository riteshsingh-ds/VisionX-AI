from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.db import get_db
router = APIRouter(tags=["health"])

@router.get("/health")
@router.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("select 1"))
    return {"status": "ok", "product": "VisionX AI"}
