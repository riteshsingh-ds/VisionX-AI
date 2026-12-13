import base64, hashlib, os
from cryptography.fernet import Fernet
from app.core.config import get_settings

def _fernet() -> Fernet:
    raw = os.getenv("CAMERA_KEY") or get_settings().jwt_secret
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(raw.encode()).digest()))
def encrypt(s: str) -> str: return _fernet().encrypt(s.encode()).decode()
def decrypt(s: str) -> str: return _fernet().decrypt(s.encode()).decode() if s else ""
