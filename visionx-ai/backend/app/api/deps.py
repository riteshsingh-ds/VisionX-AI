from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.security import decode_token
from app.database.db import get_db
from app.models.models import AuditLog, User

bearer = HTTPBearer(auto_error=False)

def user_from_token(db: Session, token: str) -> User:
    u = db.get(User, int(decode_token(token, "access")["sub"]))
    if not u or not u.is_active:
        raise HTTPException(401, "Account inactive or not found")
    return u

def current_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not cred: raise HTTPException(401, "Not authenticated")
    return user_from_token(db, cred.credentials)

def admin_only(u: User = Depends(current_user)) -> User:
    if u.role != "admin": raise HTTPException(403, "Admin only")
    return u

def audit(db: Session, user_id, action, detail=""):
    db.add(AuditLog(user_id=user_id, action=action, detail=detail[:500])); db.commit()
