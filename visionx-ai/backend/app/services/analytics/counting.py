import cv2, numpy as np
from collections import Counter
from app.services.detection.engine import Det

def foot_point(d: Det) -> tuple[float, float]:
    x1, y1, x2, y2 = d.xyxy
    return ((x1 + x2) / 2, y2)

def center_point(d: Det) -> tuple[float, float]:
    x1, y1, x2, y2 = d.xyxy
    return ((x1 + x2) / 2, (y1 + y2) / 2)

def in_polygon(pt, polygon) -> bool:
    poly = np.array(polygon, np.float32).reshape(-1, 1, 2)
    return cv2.pointPolygonTest(poly, (float(pt[0]), float(pt[1])), False) >= 0

def class_counts(dets: list[Det]) -> dict[str, int]:
    return dict(Counter(d.label for d in dets))

class LineCounter:
    """Counts tracked objects whose centre crosses an (infinite) line. Draw the line p1->p2; 'in' = crossing to the right-hand side as seen going p1->p2 in image coords (top-to-bottom line: left->right = in)."""
    def __init__(self, x1, y1, x2, y2):
        self.p1, self.p2 = (x1, y1), (x2, y2)
        self.prev: dict[int, float] = {}
        self.counted: dict[int, int] = {}
        self.in_count = self.out_count = 0
        self.by_class: dict[str, dict[str, int]] = {}

    def _side(self, pt):
        return (self.p2[1] - self.p1[1]) * (pt[0] - self.p1[0]) - (self.p2[0] - self.p1[0]) * (pt[1] - self.p1[1])

    def update(self, dets: list[Det]):
        for d in dets:
            if d.track_id is None:
                continue
            s = self._side(center_point(d)); p = self.prev.get(d.track_id); self.prev[d.track_id] = s
            if p is None or p * s >= 0:
                continue
            direction = "in" if s > 0 else "out"
            if direction == "in": self.in_count += 1
            else: self.out_count += 1
            self.by_class.setdefault(d.label, {"in": 0, "out": 0})[direction] += 1

class ZoneMonitor:
    """Raises an intrusion for each tracked object on first entry, or for every untracked detection inside (images)."""
    def __init__(self, zones: list[dict]):
        self.zones = zones
        self.inside: dict[tuple[int, int], bool] = {}

    def update(self, dets: list[Det]) -> list[dict]:
        events = []
        for z in self.zones:
            allowed = {c.lower() for c in z.get("classes") or []}
            for d in dets:
                if allowed and d.label.lower() not in allowed:
                    continue
                inside = in_polygon(foot_point(d), z["polygon"])
                if d.track_id is None:
                    if inside: events.append({"zone": z, "det": d})
                    continue
                key = (z["id"], d.track_id)
                if inside and not self.inside.get(key):
                    events.append({"zone": z, "det": d})
                self.inside[key] = inside
        return events

class RuleMonitor:
    """Fires each count-threshold rule at most once per session (avoids alert spam)."""
    def __init__(self, rules: list[dict]): self.rules, self.fired = rules, set()
    def update(self, dets: list[Det]) -> list[dict]:
        counts, out = class_counts(dets), []
        for r in self.rules:
            if r["id"] in self.fired: continue
            n = sum(counts.values()) if r["label"] == "*" else counts.get(r["label"], 0)
            if n >= r["min_count"]: self.fired.add(r["id"]); out.append(r)
        return out
