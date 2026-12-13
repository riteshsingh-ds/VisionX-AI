"""Detection engine. YOLO is loaded lazily on first use. No mock output lives here."""
import threading
from dataclasses import dataclass, asdict
from typing import Protocol
import cv2, numpy as np
from app.core.config import get_settings

@dataclass
class Det:
    label: str
    confidence: float
    xyxy: tuple[float, float, float, float]
    track_id: int | None = None
    def to_dict(self): 
        d = asdict(self); d["xyxy"] = [round(v, 1) for v in self.xyxy]; d["confidence"] = round(self.confidence, 4); return d

class Detector(Protocol):
    name: str
    def detect(self, frame: np.ndarray, conf: float, iou: float, classes: list[str] | None, track: bool) -> list[Det]: ...
    def reset_tracking(self) -> None: ...

class YoloDetector:
    def __init__(self, weights: str):
        self.name, self._weights, self._model = weights, weights, None
        self._lock = threading.Lock()  # one inference at a time; also protects tracker state

    def _load(self):
        if self._model is None:
            from ultralytics import YOLO
            self._model = YOLO(self._weights)
        return self._model

    def reset_tracking(self):
        with self._lock:
            m = self._load()
            if getattr(m, "predictor", None) is not None:
                m.predictor = None  # drops ByteTrack state

    def detect(self, frame, conf=0.4, iou=0.5, classes=None, track=False):
        with self._lock:
            m = self._load()
            ids = None
            if classes:
                inv = {v.lower(): k for k, v in m.names.items()}
                ids = [inv[c.lower()] for c in classes if c.lower() in inv]
                if not ids:
                    return []
            kw = dict(conf=conf, iou=iou, classes=ids, verbose=False)
            res = m.track(frame, persist=True, tracker="bytetrack.yaml", **kw)[0] if track else m.predict(frame, **kw)[0]
            out = []
            if res.boxes is None:
                return out
            tids = res.boxes.id.int().tolist() if (track and res.boxes.id is not None) else [None] * len(res.boxes)
            for b, tid in zip(res.boxes, tids):
                out.append(Det(m.names[int(b.cls)], float(b.conf), tuple(b.xyxy[0].tolist()), tid))
            return out

_detector: Detector | None = None
_guard = threading.Lock()

def get_detector() -> Detector:
    global _detector
    with _guard:
        if _detector is None:
            _detector = YoloDetector(get_settings().yolo_model)
        return _detector

def set_detector(d: Detector | None):  # used by tests / model switching
    global _detector
    with _guard:
        _detector = d

def annotate(frame: np.ndarray, dets: list[Det], zones: list[dict] | None = None, line=None) -> np.ndarray:
    img = frame.copy()
    for z in zones or []:
        pts = np.array(z["polygon"], np.int32).reshape(-1, 1, 2)
        cv2.polylines(img, [pts], True, (60, 60, 255), 2)
    if line:
        cv2.line(img, tuple(map(int, line[:2])), tuple(map(int, line[2:])), (255, 200, 0), 2)
    for d in dets:
        x1, y1, x2, y2 = map(int, d.xyxy)
        cv2.rectangle(img, (x1, y1), (x2, y2), (255, 160, 40), 2)
        txt = f"{'#%d ' % d.track_id if d.track_id is not None else ''}{d.label} {d.confidence*100:.0f}%"
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(img, (x1, max(0, y1 - th - 6)), (x1 + tw + 4, y1), (255, 160, 40), -1)
        cv2.putText(img, txt, (x1 + 2, max(th, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    return img
