import os, sys, tempfile
_tmp = tempfile.mkdtemp()
os.environ.update(DATABASE_URL=f"sqlite:///{_tmp}/s.db", DATA_DIR=_tmp, JWT_SECRET="x" * 40, ADMIN_EMAIL="admin@test.dev", ADMIN_PASSWORD="AdminPass123!")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "backend")]
import pytest
from app.services.detection.engine import Det, set_detector

class Scripted:
    """TEST-ONLY stand-in for YOLO so tests need no weights."""
    name = "scripted-test-detector"
    def __init__(self): self.n = 0
    def reset_tracking(self): self.n = 0
    def detect(self, frame, conf, iou, classes, track):
        x = 20 + self.n * 25; self.n += 1
        return [Det("person", 0.9, (x, 100, x + 40, 180), 1 if track else None)]

@pytest.fixture(autouse=True)
def fake():
    set_detector(Scripted()); yield; set_detector(None)
