import time, uuid
from collections import defaultdict, deque
import bcrypt, jwt
from fastapi import HTTPException, Request
from .config import get_settings

def hash_password(p: str) -> str:
    return bcrypt.hashpw(p.encode()[:72], bcrypt.gensalt()).decode()

def verify_password(p: str, h: str) -> bool:
    try:
        return bcrypt.checkpw(p.encode()[:72], h.encode())
    except ValueError:
        return False

def make_token(sub: int, kind: str, ttl_seconds: int, jti: str | None = None) -> tuple[str, str]:
    jti = jti or uuid.uuid4().hex
    now = int(time.time())
    payload = {"sub": str(sub), "type": kind, "jti": jti, "iat": now, "exp": now + ttl_seconds}
    return jwt.encode(payload, get_settings().jwt_secret, algorithm="HS256"), jti

def decode_token(token: str, kind: str) -> dict:
    try:
        data = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
    if data.get("type") != kind:
        raise HTTPException(401, "Wrong token type")
    return data

_hits: dict[str, deque] = defaultdict(deque)
def rate_limit(request: Request):
    """Simple in-memory sliding window per client IP (single-process only)."""
    ip = request.client.host if request.client else "unknown"
    q, now = _hits[ip], time.time()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= get_settings().rate_limit_per_min:
        raise HTTPException(429, "Too many requests, slow down")
    q.append(now)
