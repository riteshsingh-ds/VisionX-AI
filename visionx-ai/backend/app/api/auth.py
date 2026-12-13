from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import audit, current_user, admin_only
from app.core.config import get_settings
from app.core.security import decode_token, hash_password, make_token, rate_limit, verify_password
from app.database.db import get_db
from app.models.models import RefreshToken, User
from app.schemas.schemas import LoginIn, RefreshIn, RegisterIn

router = APIRouter(prefix="/api/auth", tags=["auth"], dependencies=[Depends(rate_limit)])

def _issue(db: Session, user: User) -> dict:
    s = get_settings()
    access, _ = make_token(user.id, "access", s.access_minutes * 60)
    refresh, jti = make_token(user.id, "refresh", s.refresh_days * 86400)
    db.add(RefreshToken(jti=jti, user_id=user.id)); db.commit()
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409, "Email already registered")
    u = User(email=email, password_hash=hash_password(body.password), full_name=body.full_name, role="user")
    db.add(u); db.commit(); audit(db, u.id, "register")
    return {"id": u.id, "email": u.email, "role": u.role}

@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(email=body.email.lower()).first()
    if not u or not verify_password(body.password, u.password_hash) or not u.is_active:
        audit(db, u.id if u else None, "login_failed", body.email)
        raise HTTPException(401, "Invalid credentials")
    audit(db, u.id, "login")
    return _issue(db, u)

@router.post("/refresh")
def refresh(body: RefreshIn, db: Session = Depends(get_db)):
    data = decode_token(body.refresh_token, "refresh")
    rt = db.query(RefreshToken).filter_by(jti=data["jti"]).first()
    if not rt or rt.revoked: raise HTTPException(401, "Refresh token revoked")
    rt.revoked = True  # rotation
    u = db.get(User, rt.user_id)
    if not u or not u.is_active: raise HTTPException(401, "Account inactive")
    return _issue(db, u)

@router.post("/logout")
def logout(body: RefreshIn, db: Session = Depends(get_db)):
    data = decode_token(body.refresh_token, "refresh")
    rt = db.query(RefreshToken).filter_by(jti=data["jti"]).first()
    if rt: rt.revoked = True; db.commit()
    return {"ok": True}

@router.get("/me")
def me(u: User = Depends(current_user)):
    return {"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role}

@router.get("/users")
def users(db: Session = Depends(get_db), _: User = Depends(admin_only)):
    return [{"id": u.id, "email": u.email, "role": u.role, "is_active": u.is_active} for u in db.query(User).all()]

@router.patch("/users/{uid}/active")
def set_active(uid: int, active: bool, db: Session = Depends(get_db), admin: User = Depends(admin_only)):
    u = db.get(User, uid)
    if not u: raise HTTPException(404, "Not found")
    u.is_active = active; db.commit(); audit(db, admin.id, "set_active", f"{uid}={active}")
    return {"id": u.id, "is_active": u.is_active}
