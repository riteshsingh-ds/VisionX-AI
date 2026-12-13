import os, tempfile
_tmp = tempfile.mkdtemp()
os.environ.update(DATABASE_URL=f"sqlite:///{_tmp}/t.db", DATA_DIR=_tmp, JWT_SECRET="test-secret-test-secret-test-secret-123",
                  ADMIN_EMAIL="admin@test.dev", ADMIN_PASSWORD="AdminPass123!", AUTH_RATE_LIMIT="1000")
import numpy as np, pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.detection.engine import Det, set_detector

class ScriptedDetector:
    """TEST-ONLY stand-in so unit tests don't need model weights. Never used by the app."""
    name = "scripted-test-detector"
    def __init__(self): self.calls = 0
    def reset_tracking(self): self.calls = 0
    def detect(self, frame, conf, iou, classes, track):
        i = self.calls; self.calls += 1
        x = 20 + i * 25  # a 'person' moving left->right across frames
        return [Det("person", 0.9, (x, 100, x + 40, 180), 1 if track else None)]

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def fake_detector():
    set_detector(ScriptedDetector()); yield; set_detector(None)

def make_user(client, email):
    client.post("/api/auth/register", json={"email": email, "password": "Password123"})
    r = client.post("/api/auth/login", json={"email": email, "password": "Password123"}).json()
    return {"Authorization": f"Bearer {r['access_token']}"}, r
