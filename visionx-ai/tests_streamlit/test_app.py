import os, time, tempfile
import cv2, numpy as np, pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "streamlit_app.py")

def test_login_register_flow():
    at = AppTest.from_file(MAIN, default_timeout=60).run(); assert not at.exception
    assert any("VisionX AI" in m.value for m in at.markdown)
    at.text_input(key="le").input("admin@test.dev"); at.text_input(key="lp").input("wrong"); at.button[0].click().run()
    assert any("Invalid" in e.value for e in at.error)
    at.text_input(key="lp").input("AdminPass123!"); at.button[0].click().run(); assert not at.exception
    assert at.session_state["user"]["role"] == "admin"

def test_register_validation_and_success():
    at = AppTest.from_file(MAIN, default_timeout=60).run()
    at.text_input(key="re").input("new@test.dev"); at.text_input(key="rp").input("short"); at.button[1].click().run()
    assert any("at least 8" in e.value for e in at.error) and "user" not in at.session_state
    at.text_input(key="rp").input("LongEnough123"); at.button[1].click().run(); assert not at.exception
    assert at.session_state["user"]["role"] == "user"                      # self-registration can never create an admin
    nav = [p for p in at.sidebar.markdown] ; assert any("Ritesh Kumar Singh" in m.value for m in at.sidebar.markdown)

def runner(page, role):
    import sys, os
    from vx import pages
    import streamlit as st
    getattr(pages, page)()

@pytest.mark.parametrize("page", ["overview", "alerts_page", "analytics_page", "history_page", "models_page", "settings_page", "about_page", "admin_page", "image_page", "video_page", "zones_page"])
def test_every_page_renders_with_empty_states(page):
    from vx import core; core.bootstrap()
    at = AppTest.from_function(runner, args=(page, "admin"), default_timeout=60)
    at.session_state["user"] = {"id": 1, "email": "admin@test.dev", "role": "admin"}
    at.run(); assert not at.exception, at.exception

def test_overview_shows_zeros_not_fake_numbers():
    from vx import core; core.bootstrap()
    at = AppTest.from_function(runner, args=("overview", "admin"), default_timeout=60); at.session_state["user"] = {"id": 1, "email": "a", "role": "admin"}; at.run()
    assert [m.value for m in at.metric][:4] == ["0", "0", "0", "0"]
    assert any("Analytics will appear" in m.value for m in at.markdown)

def frame(): return np.full((240, 320, 3), 128, np.uint8)

def test_run_image_persists_and_alerts():
    from vx import core; from app.models import models as M; core.bootstrap()
    with core.SessionLocal() as db:
        u = M.User(email="img@t.dev", password_hash="x"); db.add(u); db.commit(); uid = u.id
        db.add(M.RestrictedZone(user_id=uid, name="Gate", polygon=[[0, 0], [.3, 0], [.3, .9], [0, .9]], classes=[], severity="high")); db.add(M.AlertRule(user_id=uid, label="person", min_count=1, severity="low")); db.commit()
    sid, dets, out, lat = core.run_image(uid, frame(), 0.4, 0.5, None, "t.png")
    assert len(dets) == 1 and out.shape == frame().shape
    with core.SessionLocal() as db:
        assert db.query(M.DetectionEvent).filter_by(session_id=sid).count() == 1
        assert sorted(a.kind for a in db.query(M.Alert).filter_by(session_id=sid).all()) == ["count_threshold", "zone_intrusion"]
    from vx.pages import _downloads  # report builders on persisted data
    from app.services.analytics import reports
    with core.SessionLocal() as db:
        s = db.get(M.DetectionSession, sid); ev = db.query(M.DetectionEvent).filter_by(session_id=sid).all()
        assert reports.build_pdf(s, ev, []).startswith(b"%PDF") and "person" in reports.build_csv(sid, ev)

def test_video_background_thread_tracking_and_h264():
    from vx import core; from app.models import models as M; core.bootstrap()
    with core.SessionLocal() as db:
        u = M.User(email="vid@t.dev", password_hash="x"); db.add(u); db.commit(); uid = u.id
    p = os.path.join(tempfile.mkdtemp(), "v.mp4"); w = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 10, (320, 240))
    for _ in range(12): w.write(frame())
    w.release()
    sid = core.start_video(uid, open(p, "rb").read(), ".mp4", "v.mp4", 0.4, 1, True, [160, 0, 160, 240])
    for _ in range(100):
        s = core.get_session(sid)
        if s.status in ("done", "failed"): break
        time.sleep(0.2)
    assert s.status == "done", s.error
    assert s.summary["unique_tracked"] == {"person": 1} and s.summary["line_crossing"]["in"] == 1 and s.summary["browser_playable"] is True

def test_live_stats_thread_safe_accumulator():
    from vx import core; from app.models import models as M; core.bootstrap()
    with core.SessionLocal() as db:
        u = M.User(email="live@t.dev", password_hash="x"); db.add(u); db.commit(); uid = u.id
        db.add(M.RestrictedZone(user_id=uid, name="Z", polygon=[[0, 0], [1, 0], [1, 1], [0, 1]], classes=[], severity="high")); db.commit()
    from app.services.detection.engine import Det
    ls = core.LiveStats()
    for i in range(3): ls.record([Det("person", .9, (10, 10, 50, 50), 7)], 12.0, 320, 240, uid)
    assert ls.frames == 3 and len(ls.uniq) == 1 and len(ls.alerts) == 1      # one entry alert for tracked id
    sid = core.save_live(uid, ls)
    with core.SessionLocal() as db: assert db.query(M.Alert).filter_by(session_id=sid).count() == 1
