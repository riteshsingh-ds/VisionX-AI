import io, time
import cv2, numpy as np
from tests.conftest import make_user
from app.services.analytics.counting import LineCounter, ZoneMonitor
from app.services.detection.engine import Det

def png(w=320, h=240):
    ok, b = cv2.imencode(".png", np.full((h, w, 3), 128, np.uint8)); return b.tobytes()

def test_health(client): assert client.get("/health").json()["status"] == "ok" and client.get("/api/health").status_code == 200

def test_auth_flow(client):
    assert client.get("/api/detect/../sessions").status_code in (401, 404)
    h, tok = make_user(client, "a@test.dev")
    assert client.get("/api/auth/me", headers=h).json()["role"] == "user"
    assert client.post("/api/auth/register", json={"email": "a@test.dev", "password": "Password123"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "a@test.dev", "password": "wrong-pass"}).status_code == 401
    new = client.post("/api/auth/refresh", json={"refresh_token": tok["refresh_token"]})
    assert new.status_code == 200
    assert client.post("/api/auth/refresh", json={"refresh_token": tok["refresh_token"]}).status_code == 401  # rotated
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok['refresh_token']}"}).status_code == 401  # wrong type

def test_admin_bootstrap_and_rbac(client):
    r = client.post("/api/auth/login", json={"email": "admin@test.dev", "password": "AdminPass123!"}).json()
    adm = {"Authorization": f"Bearer {r['access_token']}"}
    assert client.get("/api/auth/users", headers=adm).status_code == 200
    h, _ = make_user(client, "b@test.dev")
    assert client.get("/api/auth/users", headers=h).status_code == 403

def test_image_detection_persists_and_isolated(client):
    h1, _ = make_user(client, "c@test.dev"); h2, _ = make_user(client, "d@test.dev")
    r = client.post("/api/detect/image", headers=h1, files={"file": ("x.png", png(), "image/png")})
    assert r.status_code == 200, r.text
    j = r.json(); assert j["summary"]["counts"] == {"person": 1}
    assert client.get(j["annotated_url"], headers=h1).status_code == 200
    assert client.get(f"/api/sessions/{j['id']}", headers=h2).status_code == 404        # ownership
    assert client.get(j["annotated_url"], headers=h2).status_code == 404
    assert client.get("/api/analytics/summary", headers=h1).json()["total_detections"] == 1
    assert client.get("/api/analytics/summary", headers=h2).json()["total_detections"] == 0  # empty = zeros
    csv = client.get(f"/api/sessions/{j['id']}/report?format=csv", headers=h1)
    assert "person" in csv.text and csv.headers["content-type"].startswith("text/csv")

def test_file_validation(client):
    h, _ = make_user(client, "e@test.dev")
    assert client.post("/api/detect/image", headers=h, files={"file": ("x.txt", b"hi", "text/plain")}).status_code == 415
    assert client.post("/api/detect/image", headers=h, files={"file": ("x.png", b"not an image", "image/png")}).status_code == 400
    assert client.post("/api/detect/video", headers=h, files={"file": ("x.mp4", b"junk", "video/mp4")}).status_code == 400

def test_zone_alert_on_image(client):
    h, _ = make_user(client, "f@test.dev")
    client.post("/api/zones", headers=h, json={"name": "Gate", "polygon": [[0, 0], [0.3, 0], [0.3, 0.9], [0, 0.9]]})
    j = client.post("/api/detect/image", headers=h, files={"file": ("x.png", png(), "image/png")}).json()
    al = client.get("/api/alerts", headers=h).json()
    assert len(al) == 1 and "Gate" in al[0]["message"] and al[0]["severity"] == "high"

def test_video_tracking_counting_zone(client):
    h, _ = make_user(client, "g@test.dev")
    client.post("/api/zones", headers=h, json={"name": "Z", "polygon": [[0.5, 0], [1, 0], [1, 1], [0.5, 1]]})
    import tempfile, os
    p = os.path.join(tempfile.mkdtemp(), "v.mp4")
    wr = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 10, (320, 240))
    for _ in range(12): wr.write(np.full((240, 320, 3), 100, np.uint8))
    wr.release()
    r = client.post("/api/detect/video", headers=h, files={"file": ("v.mp4", open(p, "rb"), "video/mp4")}, data={"line": "160,0,160,240"})
    assert r.status_code == 202, r.text
    sid = r.json()["session_id"]
    for _ in range(50):
        s = client.get(f"/api/sessions/{sid}", headers=h).json()
        if s["status"] in ("done", "failed"): break
        time.sleep(0.2)
    assert s["status"] == "done", s
    assert s["summary"]["unique_tracked"] == {"person": 1}            # one ID, not 12 duplicates
    assert s["summary"]["line_crossing"]["in"] == 1                     # crossed x=160 once
    assert len(client.get("/api/alerts", headers=h).json()) == 1        # entered zone once
    assert client.get(f"/api/sessions/{sid}/output", headers=h).status_code == 200

def test_line_counter_and_zone_units():
    lc = LineCounter(100, 0, 100, 200)
    for x in (50, 80, 120, 150): lc.update([Det("car", .9, (x - 5, 90, x + 5, 110), 7)])
    assert (lc.in_count, lc.out_count) == (1, 0)
    for x in (140, 90): lc.update([Det("car", .9, (x - 5, 90, x + 5, 110), 7)])
    assert lc.out_count == 1
    zm = ZoneMonitor([{"id": 1, "name": "z", "polygon": [[0, 0], [50, 0], [50, 50], [0, 50]], "classes": ["person"], "severity": "high"}])
    assert zm.update([Det("car", .9, (10, 10, 30, 30), 1)]) == []       # class filter
    assert len(zm.update([Det("person", .9, (10, 10, 30, 30), 2)])) == 1
    assert zm.update([Det("person", .9, (12, 12, 30, 30), 2)]) == []    # no re-alert while inside

def test_websocket_live(client):
    _, tok = make_user(client, "h@test.dev")
    with client.websocket_connect(f"/api/ws/live?token={tok['access_token']}") as ws:
        ws.send_bytes(cv2.imencode(".jpg", np.zeros((120, 160, 3), np.uint8))[1].tobytes())
        m = ws.receive_json()
        assert m["counts"] == {"person": 1} and m["latency_ms"] >= 0 and "fps_measured" in m
    from starlette.websockets import WebSocketDisconnect
    import pytest
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/api/ws/live?token=bad"): pass
