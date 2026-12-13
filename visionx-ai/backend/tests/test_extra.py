import io, zipfile, os
import cv2, numpy as np
from tests.conftest import make_user
from app.core.crypto import decrypt
from app.database.db import SessionLocal
from app.models.models import Camera
from app.services.training.dataset import safe_extract, validate
import pytest, tempfile, pathlib

def adm(client):
    r = client.post("/api/auth/login", json={"email": "admin@test.dev", "password": "AdminPass123!"}).json()
    return {"Authorization": f"Bearer {r['access_token']}"}
def png(): return cv2.imencode(".png", np.full((240, 320, 3), 128, np.uint8))[1].tobytes()

def test_camera_secret_never_leaks_and_isolated(client):
    h, _ = make_user(client, "cam1@test.dev"); h2, _ = make_user(client, "cam2@test.dev")
    r = client.post("/api/cameras", headers=h, json={"name": "Gate", "source_type": "stream", "source": "rtsp://admin:SuperSecret@10.0.0.5:554/live"}).json()
    assert "SuperSecret" not in str(r) and "***" in r["source"]
    assert "SuperSecret" not in str(client.get("/api/cameras", headers=h).json())
    db = SessionLocal(); c = db.get(Camera, r["id"]); assert "SuperSecret" not in c.source_enc and "SuperSecret" in decrypt(c.source_enc); db.close()
    assert client.delete(f"/api/cameras/{r['id']}", headers=h2).status_code == 404
    assert client.post("/api/cameras", headers=h, json={"name": "x", "source_type": "stream", "source": "file:///etc/passwd"}).status_code == 422

def test_camera_unreachable_marked_offline(client):
    h, _ = make_user(client, "cam3@test.dev")
    cid = client.post("/api/cameras", headers=h, json={"name": "Dead", "source_type": "stream", "source": "rtsp://127.0.0.1:9/none"}).json()["id"]
    assert client.post(f"/api/cameras/{cid}/test", headers=h).json()["status"] == "offline"

def test_rules_zone_validation_and_pdf(client):
    h, _ = make_user(client, "r1@test.dev")
    assert client.post("/api/zones", headers=h, json={"name": "bad", "polygon": [[0, 0], [500, 0], [5, 5]]}).status_code == 422
    client.post("/api/rules", headers=h, json={"label": "person", "min_count": 1, "severity": "medium"})
    j = client.post("/api/detect/image", headers=h, files={"file": ("x.png", png(), "image/png")}).json()
    assert [a["kind"] for a in client.get("/api/alerts", headers=h).json()] == ["count_threshold"]
    pdf = client.get(f"/api/sessions/{j['id']}/report?format=pdf", headers=h); assert pdf.content[:4] == b"%PDF"
    c = client.get("/api/analytics/charts", headers=h).json(); assert c["by_source"] == {"image": 1} and sum(x["count"] for x in c["confidence"]) == 1

def test_admin_only_endpoints(client):
    h, _ = make_user(client, "u9@test.dev"); a = adm(client)
    for m, p in [("get", "/api/admin/stats"), ("get", "/api/admin/logs"), ("get", "/api/training/jobs")]:
        assert getattr(client, m)(p, headers=h).status_code == 403
    assert client.post("/api/models/upload", headers=h, files={"file": ("m.pt", b"x")}, data={"name": "n"}).status_code == 403
    s = client.get("/api/admin/stats", headers=a).json(); assert s["users"] >= 1 and "storage_bytes" in s
    assert client.put("/api/admin/settings/retention?days=30", headers=a).json()["retention_days"] == 30
    assert client.post("/api/models/upload", headers=a, files={"file": ("m.exe", b"x")}, data={"name": "n"}).status_code == 415
    assert client.post("/api/models/upload", headers=a, files={"file": ("m.pt", b"not a model")}, data={"name": "n"}).status_code in (422,)
    assert any(m["kind"] == "pretrained" for m in client.get("/api/models", headers=h).json())

def make_zip(files: dict) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for k, v in files.items(): z.writestr(k, v)
    return b.getvalue()

def good_ds(label="0 0.5 0.5 0.2 0.2"):
    f = {"ds/data.yaml": "path: .\ntrain: images/train\nval: images/val\nnames: [cat, dog]\n"}
    for sp in ("train", "val"):
        f[f"ds/images/{sp}/a.jpg"] = png(); f[f"ds/labels/{sp}/a.txt"] = label
    return f

def test_dataset_validation_and_zip_slip(tmp_path):
    z = tmp_path / "g.zip"; z.write_bytes(make_zip(good_ds())); safe_extract(z, tmp_path / "ok")
    errs, info, y = validate(tmp_path / "ok"); assert errs == [] and info["nc"] == 2 and info["train_images"] == 1 and y.name == "data_abs.yaml"
    z2 = tmp_path / "b.zip"; z2.write_bytes(make_zip(good_ds("5 0.5 0.5 0.2 0.2"))); safe_extract(z2, tmp_path / "bad")
    assert "Bad label" in validate(tmp_path / "bad")[0][0]
    z3 = tmp_path / "s.zip"; z3.write_bytes(make_zip({"../evil.txt": "x"}))
    with pytest.raises(ValueError): safe_extract(z3, tmp_path / "slip")

def test_training_endpoint_rejects_invalid_dataset(client):
    a = adm(client)
    r = client.post("/api/training/jobs", headers=a, files={"dataset": ("d.zip", make_zip({"readme.txt": "hi"}), "application/zip")}, data={"epochs": 1})
    assert r.status_code == 422 and "data.yaml" in str(r.json())
    r = client.post("/api/training/jobs", headers=a, files={"dataset": ("d.zip", make_zip(good_ds("9 1 1 1 1")), "application/zip")})
    assert r.status_code == 422
