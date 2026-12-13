
import io
import json
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st

from vx import core
from vx.ui import empty, pill, sev_tone
from app.models import models as M
from app.services.analytics import reports
from app.services.detection.engine import YoloDetector, annotate, get_detector, set_detector


U = core.user


def _classes(s):
    return [c.strip() for c in s.split(",") if c.strip()] or None


def _bgr(file) -> np.ndarray | None:
    return cv2.imdecode(
        np.frombuffer(file.getvalue(), np.uint8),
        cv2.IMREAD_COLOR
    )


# ------------------------------------------------------------------
# VisionX AI Home Hero
# ------------------------------------------------------------------

def visionx_hero():
    """Render the Overview hero using Streamlit's dedicated HTML renderer.

    The vx-home-* class names are intentionally scoped so this hero does not
    conflict with the separate global header/ticker in vx/ui.py.
    """

    st.html("""
    <style>
        .vx-home-hero {
            position: relative;
            isolation: isolate;
            overflow: hidden;
            padding: clamp(28px, 4vw, 48px) clamp(20px, 4vw, 38px);
            border-radius: 22px;
            background:
                linear-gradient(105deg, rgba(4,10,28,.97), rgba(5,20,48,.88), rgba(5,10,28,.76)),
                url("https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?auto=format&fit=crop&w=1600&q=85") center/cover;
            border: 1px solid rgba(55,150,255,.55);
            box-shadow: 0 0 28px rgba(0,125,255,.18);
        }
        .vx-home-hero::before {
            content: "";
            position: absolute;
            z-index: -1;
            width: 260px;
            height: 260px;
            right: -75px;
            top: -110px;
            background: #087bff;
            filter: blur(110px);
            opacity: .38;
        }
        .vx-home-tag {
            display: inline-block;
            padding: 7px 14px;
            border-radius: 30px;
            color: #8be9ff;
            background: rgba(0,150,255,.13);
            border: 1px solid rgba(0,180,255,.5);
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
        }
        .vx-home-title {
            color: #fff;
            font-size: clamp(36px, 5vw, 60px);
            line-height: 1.12;
            font-weight: 900;
            letter-spacing: 1px;
            margin: 17px 0 10px;
            text-shadow: 0 0 20px rgba(0,150,255,.65);
        }
        .vx-home-title span { color: #42caff; }
        .vx-home-subtitle {
            color: #d2e3fa;
            font-size: 16px;
            line-height: 1.7;
            max-width: 680px;
        }
        .vx-home-marquee {
            overflow: hidden;
            white-space: nowrap;
            margin-top: 27px;
            padding: 13px 0 5px;
            border-top: 1px solid rgba(100,180,255,.25);
            color: #75dcff;
            font-size: 12px;
            font-weight: 800;
            letter-spacing: .5px;
        }
        .vx-home-marquee-track {
            display: flex;
            width: max-content;
            animation: vx-home-scroll 30s linear infinite;
        }
        .vx-home-marquee-group {
            display: flex;
            flex: 0 0 auto;
            align-items: center;
            gap: 28px;
            padding-right: 28px;
        }
        .vx-home-marquee:hover .vx-home-marquee-track {
            animation-play-state: paused;
        }
        @keyframes vx-home-scroll {
            from { transform: translateX(0); }
            to { transform: translateX(-50%); }
        }
        .vx-home-features {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 16px;
            margin-top: 16px;
        }
        .vx-home-feature {
            min-height: 125px;
            padding: 20px 14px;
            border-radius: 15px;
            text-align: center;
            background: linear-gradient(145deg, rgba(18,35,70,.95), rgba(8,17,38,.95));
            border: 1px solid rgba(80,150,255,.3);
            color: #e3efff;
            transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
        }
        .vx-home-feature:hover {
            transform: translateY(-5px);
            border-color: #19caff;
            box-shadow: 0 0 22px rgba(0,170,255,.3);
        }
        .vx-home-feature-icon { font-size: 28px; margin-bottom: 9px; }
        .vx-home-feature-title { font-size: 15px; font-weight: 800; color: #fff; }
        .vx-home-feature-desc { font-size: 12px; color: #a9c7eb; margin-top: 6px; }
        @media (max-width: 640px) {
            .vx-home-hero { padding: 28px 20px; border-radius: 16px; }
            .vx-home-subtitle { font-size: 14px; }
            .vx-home-features { grid-template-columns: 1fr; gap: 10px; }
            .vx-home-feature { min-height: auto; }
        }
        @media (prefers-reduced-motion: reduce) {
            .vx-home-marquee-track { animation: none; }
            .vx-home-feature { transition: none; }
        }
    </style>

    <section class="vx-home-hero">
        <div class="vx-home-tag">✦ AI POWERED COMPUTER VISION</div>
        <div class="vx-home-title">VISIONX <span>AI</span></div>
        <div class="vx-home-subtitle">
            See More. Detect Smarter. Understand Everything.<br>
            Experience intelligent object detection, real-time tracking
            and advanced visual analytics.
        </div>
        <div class="vx-home-marquee" aria-label="VisionX AI capabilities">
            <div class="vx-home-marquee-track">
                <div class="vx-home-marquee-group">
                    <span>⚡ REAL-TIME OBJECT DETECTION</span>
                    <span>•</span>
                    <span>🎯 MULTI-OBJECT TRACKING</span>
                    <span>•</span>
                    <span>📊 SMART ANALYTICS</span>
                    <span>•</span>
                    <span>🛡️ RESTRICTED ZONE MONITORING</span>
                    <span>•</span>
                    <span>🧠 AI-POWERED VISUAL INTELLIGENCE</span>
                    <span>•</span>
                </div>
                <div class="vx-home-marquee-group" aria-hidden="true">
                    <span>⚡ REAL-TIME OBJECT DETECTION</span>
                    <span>•</span>
                    <span>🎯 MULTI-OBJECT TRACKING</span>
                    <span>•</span>
                    <span>📊 SMART ANALYTICS</span>
                    <span>•</span>
                    <span>🛡️ RESTRICTED ZONE MONITORING</span>
                    <span>•</span>
                    <span>🧠 AI-POWERED VISUAL INTELLIGENCE</span>
                    <span>•</span>
                </div>
            </div>
        </div>
    </section>

    <div class="vx-home-features">
        <div class="vx-home-feature">
            <div class="vx-home-feature-icon">🎯</div>
            <div class="vx-home-feature-title">Object Detection</div>
            <div class="vx-home-feature-desc">Intelligent AI object recognition</div>
        </div>
        <div class="vx-home-feature">
            <div class="vx-home-feature-icon">📹</div>
            <div class="vx-home-feature-title">Live Intelligence</div>
            <div class="vx-home-feature-desc">Real-time camera analysis</div>
        </div>
        <div class="vx-home-feature">
            <div class="vx-home-feature-icon">📊</div>
            <div class="vx-home-feature-title">Smart Analytics</div>
            <div class="vx-home-feature-desc">Visual insights and reports</div>
        </div>
    </div>
    """)


# ------------------------------------------------------------------
# Overview
# ------------------------------------------------------------------

def overview():

    visionx_hero()

    st.write("")

    with core.SessionLocal() as db:
        u = db.get(M.User, U()["id"])
        s = core.detect_api.summary(db=db, u=u)
        al = core.detect_api.list_alerts(db=db, u=u, limit=5)
        ss = core.detect_api.list_sessions(db=db, u=u, limit=5)

    st.subheader("📊 Your Detection Overview")

    c = st.columns(5)

    c[0].metric("Total detections", s["total_detections"])
    c[1].metric("Detection sessions", s["sessions"])
    c[2].metric("Unique tracked", s["unique_tracked_objects"])
    c[3].metric("Alerts generated", s["alerts"])

    c[4].metric(
        "Avg confidence",
        "—" if s["avg_confidence"] is None
        else f'{s["avg_confidence"] * 100:.1f}%'
    )

    a, b = st.columns(2)

    with a:
        st.subheader("Object categories")

        if s["by_class"]:
            st.bar_chart(
                pd.Series(s["by_class"], name="detections"),
                color="#4f8cff"
            )
        else:
            empty(
                "🔎",
                "Analytics will appear after your first detection session."
            )

    with b:
        st.subheader("Recent alerts")

        if not al:
            empty("✅", "All clear. No alerts recorded.")

        for x in al:
            st.markdown(
                f'{x["message"]} '
                f'{pill(x["severity"], sev_tone(x["severity"]))}',
                unsafe_allow_html=True
            )

    st.subheader("Recent sessions")

    if not ss:
        empty("🎯", "No objects detected yet.")

    else:
        st.dataframe(
            pd.DataFrame([
                {
                    "id": x["id"],
                    "type": x["source_type"],
                    "source": x["source_name"],
                    "status": x["status"],
                    "detections": (x["summary"] or {}).get("total_detections")
                }
                for x in ss
            ]),
            hide_index=True,
            use_container_width=True
        )


# ------------------------------------------------------------------
# Image
# ------------------------------------------------------------------

def image_page():

    st.header("Image detection")

    f = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png", "bmp", "webp"]
    )

    a, b, c = st.columns([2, 2, 1])

    conf = a.slider("Confidence", 0.05, 0.95, 0.4, 0.05)
    cl = b.text_input("Classes (e.g. person,car; blank = all)")

    go = c.button(
        "Run detection",
        type="primary",
        disabled=f is None,
        use_container_width=True
    )

    if f is None:
        return empty("🖼️", "Upload an image to run real YOLO detection on it.")

    frame = _bgr(f)

    if frame is None:
        return st.error("File is not a valid image")

    if go:

        with st.spinner("Running YOLO…"):

            try:
                sid, dets, out, lat = core.run_image(
                    U()["id"],
                    frame,
                    conf,
                    0.5,
                    _classes(cl),
                    f.name
                )

            except Exception as e:
                return st.error(f"Detection model unavailable: {e}")

        st.session_state["img_res"] = (
            sid,
            [d.to_dict() for d in dets],
            cv2.imencode(".jpg", out)[1].tobytes(),
            lat
        )

    l, r = st.columns(2)

    l.subheader("Original")
    l.image(frame, channels="BGR", use_container_width=True)

    res = st.session_state.get("img_res")
    r.subheader("Processed")

    if not res:
        return r.info("Run detection to see results.")

    sid, dets, jpg, lat = res

    r.image(jpg, use_container_width=True)

    r.download_button(
        "Download annotated image",
        jpg,
        f"visionx_{sid}.jpg",
        "image/jpeg"
    )

    st.caption(
        f"{len(dets)} objects · {lat:.0f} ms · "
        f"model {get_detector().name} · session #{sid}"
    )

    if dets:
        st.dataframe(
            pd.DataFrame([
                {
                    "class": d["label"],
                    "confidence": round(d["confidence"], 3),
                    "box": d["xyxy"]
                }
                for d in dets
            ]),
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("No objects detected yet. Try lowering the confidence threshold.")


# ------------------------------------------------------------------
# Video
# ------------------------------------------------------------------

def video_page():

    st.header("Video analysis")

    f = st.file_uploader(
        "Upload a video",
        type=["mp4", "avi", "mov", "mkv", "webm"]
    )

    a, b, c = st.columns(3)

    conf = a.slider("Confidence", 0.05, 0.95, 0.4, 0.05)
    skip = b.number_input("Process every Nth frame", 1, 60, 3)
    track = c.toggle("Multi-object tracking", True)

    line = st.text_input("Count line x1,y1,x2,y2 in pixels (optional)")

    if st.button("Process video", type="primary", disabled=f is None):

        try:
            ln = [float(v) for v in line.split(",")] if line.strip() else None
            assert ln is None or len(ln) == 4

        except Exception:
            return st.error("Line must be 'x1,y1,x2,y2'")

        try:
            st.session_state["vid_sid"] = core.start_video(
                U()["id"],
                f.getvalue(),
                Path(f.name).suffix.lower(),
                f.name,
                conf,
                int(skip),
                track,
                ln
            )

        except ValueError as e:
            return st.error(str(e))

    sid = st.session_state.get("vid_sid")

    if not sid:
        return empty(
            "🎬",
            "Upload a video to track and count objects frame by frame."
        )

    bar = st.progress(0.0, "Queued…")
    s = core.get_session(sid)

    while s.status in ("queued", "running"):
        bar.progress(
            min(1.0, s.progress),
            f"Processing… {int(s.progress * 100)}%"
        )
        time.sleep(1)
        s = core.get_session(sid)

    bar.empty()

    if s.status == "failed":
        return st.error(s.error or "Processing failed")

    sm = s.summary

    st.success(f"Session #{sid} done")

    if s.output_path and Path(s.output_path).exists():

        data = Path(s.output_path).read_bytes()

        if sm.get("browser_playable"):
            st.video(data)
        else:
            st.warning(
                "Could not re-encode to H.264 "
                "(ffmpeg unavailable); download the file to watch it."
            )

        st.download_button(
            "Download annotated video",
            data,
            f"visionx_{sid}.mp4",
            "video/mp4"
        )

    c = st.columns(4)

    c[0].metric("Frames processed", sm["frames_processed"])
    c[1].metric("Detections", sm["total_detections"])

    c[2].metric(
        "Unique tracked",
        sum(sm["unique_tracked"].values())
        if sm["unique_tracked"] else 0
    )

    lc = sm.get("line_crossing")

    c[3].metric(
        "Line in / out",
        f'{lc["in"]} / {lc["out"]}' if lc else "no line set"
    )

    _downloads(sid)


# ------------------------------------------------------------------
# Live
# ------------------------------------------------------------------

def live_page():

    st.header("Live detection")

    from streamlit_webrtc import RTCConfiguration, webrtc_streamer
    import av

    if "live" not in st.session_state:
        st.session_state["live"] = core.LiveStats()

    ls: core.LiveStats = st.session_state["live"]
    uid = U()["id"]

    a, b, c = st.columns(3)

    conf = a.slider("Confidence", 0.05, 0.95, 0.4, 0.05)
    track = b.toggle("Tracking (one stream at a time)", False)
    cl = c.text_input("Classes (blank = all)")

    box = {"conf": conf, "track": track, "cl": _classes(cl)}

    det = get_detector()

    def callback(frame):

        img = frame.to_ndarray(format="bgr24")
        t0 = time.perf_counter()

        try:
            dets = det.detect(
                img,
                box["conf"],
                0.5,
                box["cl"],
                box["track"]
            )

        except Exception:
            return frame

        lat = (time.perf_counter() - t0) * 1000

        h, w = img.shape[:2]

        ls.record(dets, lat, w, h, uid)

        return av.VideoFrame.from_ndarray(
            annotate(img, dets),
            format="bgr24"
        )

    ctx = webrtc_streamer(
        key="vx-live",
        video_frame_callback=callback,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True,
        rtc_configuration=RTCConfiguration({
            "iceServers": [
                {"urls": ["stun:stun.l.google.com:19302"]}
            ]
        })
    )

    if not ctx.state.playing:

        st.markdown(
            f'{pill("not connected")}',
            unsafe_allow_html=True
        )

        empty(
            "📷",
            "Connect a camera to begin live intelligence. "
            "Click START and allow camera access. "
            "If the video never starts, your network may block WebRTC "
            "(a TURN server is needed) - use the snapshot tool below."
        )

    else:

        st.markdown(
            pill("processing", "green"),
            unsafe_allow_html=True
        )

        ph = st.empty()

        while ctx.state.playing:

            with ls.lock:
                fps = ls.fps
                lat = ls.lat
                fr = ls.frames
                counts = dict(ls.counts)
                uq = len(ls.uniq)

            with ph.container():

                m = st.columns(4)

                m[0].metric("Processing FPS (measured)", f"{fps:.1f}")
                m[1].metric("Inference latency", f"{lat:.0f} ms")
                m[2].metric("Frames", fr)
                m[3].metric("Unique tracked", uq)

                st.write(counts if counts else "No objects detected yet.")

            time.sleep(1)

    if ls.frames and not ctx.state.playing:

        st.caption(
            f"Last live run: {ls.frames} frames, {len(ls.events)} detections."
        )

        if st.button("Save this live session to history"):
            st.success(
                f"Saved as session #{core.save_live(uid, ls)}"
            )
            ls.reset()

    st.divider()
    st.subheader("Snapshot fallback")

    snap = st.camera_input("Take a photo to detect (works without WebRTC)")

    if snap is not None:

        frame = _bgr(snap)

        sid, dets, out, lat = core.run_image(
            uid,
            frame,
            conf,
            0.5,
            _classes(cl),
            "camera snapshot"
        )

        st.image(
            out,
            channels="BGR",
            caption=f"{len(dets)} objects · {lat:.0f} ms · session #{sid}",
            use_container_width=True
        )


# ------------------------------------------------------------------
# Zones
# ------------------------------------------------------------------

def zones_page():

    st.header("Restricted zones")

    from streamlit_image_coordinates import streamlit_image_coordinates as xy

    ref = st.file_uploader(
        "Reference frame from your camera",
        type=["jpg", "jpeg", "png"],
        key="zref"
    )

    with core.SessionLocal() as db:
        zones = db.query(M.RestrictedZone).filter_by(
            user_id=U()["id"],
            is_active=True
        ).all()

    if ref is None:

        empty(
            "📍",
            "Upload a reference frame, then click to place polygon points."
        )

    else:

        img = _bgr(ref)

        W = 700

        img = cv2.resize(
            img,
            (W, int(img.shape[0] * W / img.shape[1]))
        )

        h = img.shape[0]
        pts = st.session_state.setdefault("zpts", [])

        for z in zones:
            cv2.polylines(
                img,
                [np.array([[x * W, y * h] for x, y in z.polygon], np.int32)],
                True,
                (60, 60, 255),
                2
            )

        if pts:

            cv2.polylines(
                img,
                [np.array([[x * W, y * h] for x, y in pts], np.int32)],
                False,
                (255, 140, 60),
                2
            )

            for x, y in pts:
                cv2.circle(
                    img,
                    (int(x * W), int(y * h)),
                    4,
                    (255, 140, 60),
                    -1
                )

        click = xy(
            cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
            key=f"zc{len(pts)}"
        )

        if click and click != st.session_state.get("zlast"):

            st.session_state["zlast"] = click

            pts.append([
                click["x"] / click["width"],
                click["y"] / click["height"]
            ])

            st.rerun()

        a, b, c, d = st.columns([2, 2, 1, 1])

        name = a.text_input("Zone name")
        cl = b.text_input("Classes (blank = all)")
        sev = c.selectbox("Severity", ["high", "medium", "low"])

        d.write("")
        d.write("")

        if d.button("Undo point", disabled=not pts):
            pts.pop()
            st.rerun()

        if st.button(
            "Save zone",
            type="primary",
            disabled=len(pts) < 3 or not name
        ):

            with core.SessionLocal() as db:

                db.add(
                    M.RestrictedZone(
                        user_id=U()["id"],
                        name=name,
                        polygon=pts,
                        classes=[
                            x.strip()
                            for x in cl.split(",")
                            if x.strip()
                        ],
                        severity=sev
                    )
                )

                db.commit()

            st.session_state["zpts"] = []
            st.rerun()

    st.subheader("Your zones")

    if not zones:
        empty(
            "🛡️",
            "No restricted zones yet. Draw one to start intrusion monitoring."
        )

    for z in zones:

        c1, c2 = st.columns([5, 1])

        c1.markdown(
            f'**{z.name}** '
            f'{pill(z.severity, sev_tone(z.severity))} · '
            f'{", ".join(z.classes) or "all classes"}',
            unsafe_allow_html=True
        )

        if c2.button("Delete", key=f"dz{z.id}"):

            with core.SessionLocal() as db:
                db.delete(db.get(M.RestrictedZone, z.id))
                db.commit()

            st.rerun()

    st.caption(
        "Zones apply automatically to image, video and live detection."
    )


# ------------------------------------------------------------------
# Alerts / Analytics / History
# ------------------------------------------------------------------

def alerts_page():

    st.header("Alerts center")

    with core.SessionLocal() as db:
        al = core.detect_api.list_alerts(
            db=db,
            u=db.get(M.User, U()["id"]),
            limit=200
        )

    if not al:
        return empty("✅", "All clear. No alerts recorded.")

    st.dataframe(
        pd.DataFrame(al)[
            ["created_at", "severity", "kind", "message", "session_id"]
        ],
        hide_index=True,
        use_container_width=True
    )


def analytics_page():

    st.header("Analytics")

    with core.SessionLocal() as db:

        u = db.get(M.User, U()["id"])
        s = core.detect_api.summary(db=db, u=u)
        ch = core.admin_api.charts(db=db, u=u)

    if not s["total_detections"]:
        return empty(
            "📊",
            "Analytics will appear after your first detection session."
        )

    a, b = st.columns(2)

    a.subheader("Detections over time")

    a.line_chart(
        pd.DataFrame(ch["timeline"]).set_index("date")["count"],
        color="#4f8cff"
    )

    b.subheader("Object categories")

    b.bar_chart(
        pd.Series(s["by_class"]),
        color="#8b5cf6"
    )

    a.subheader("Confidence distribution (≥50%)")

    a.bar_chart(
        pd.DataFrame(ch["confidence"]).set_index("range")["count"],
        color="#22d3ee"
    )

    b.subheader("Sessions by source")

    b.bar_chart(
        pd.Series(ch["by_source"]),
        color="#34d399"
    )


def _downloads(sid: int):

    with core.SessionLocal() as db:

        s = db.get(M.DetectionSession, sid)

        ev = db.query(M.DetectionEvent).filter_by(
            session_id=sid
        ).order_by(M.DetectionEvent.id).all()

        al = db.query(M.Alert).filter_by(session_id=sid).all()

        j = json.dumps(
            {
                "session": {
                    "id": s.id,
                    "type": s.source_type,
                    "source": s.source_name,
                    "model": s.model_name,
                    "summary": s.summary
                },
                "alerts": [
                    {
                        "severity": a.severity,
                        "message": a.message
                    }
                    for a in al
                ],
                "events": [
                    {
                        "frame": e.frame_index,
                        "label": e.label,
                        "confidence": e.confidence,
                        "track_id": e.track_id,
                        "bbox": [e.x1, e.y1, e.x2, e.y2]
                    }
                    for e in ev
                ]
            },
            default=str
        )

        csv, pdf = reports.build_csv(sid, ev), reports.build_pdf(s, ev, al)

    c = st.columns(3)

    c[0].download_button(
        "CSV",
        csv,
        f"visionx_{sid}.csv",
        "text/csv",
        key=f"c{sid}"
    )

    c[1].download_button(
        "JSON",
        j,
        f"visionx_{sid}.json",
        "application/json",
        key=f"j{sid}"
    )

    c[2].download_button(
        "PDF",
        pdf,
        f"visionx_{sid}.pdf",
        "application/pdf",
        key=f"p{sid}"
    )


def history_page():

    st.header("Detection history & reports")

    with core.SessionLocal() as db:
        ss = core.detect_api.list_sessions(
            db=db,
            u=db.get(M.User, U()["id"]),
            limit=100
        )

    if not ss:
        return empty("🗂️", "No objects detected yet.")

    for x in ss:

        with st.expander(
            f'#{x["id"]} · {x["source_type"]} · '
            f'{x["source_name"]} · {x["status"]} · '
            f'{(x["summary"] or {}).get("total_detections", 0)} detections'
        ):

            st.caption(f'{x["created_at"]} · model {x["model"]}')

            st.json(x["summary"] or {}, expanded=False)

            _downloads(x["id"])


# ------------------------------------------------------------------
# Models / Admin / Settings / About
# ------------------------------------------------------------------

BASES = [
    "yolov8n.pt",
    "yolov8s.pt",
    "yolov8m.pt",
    "yolo11n.pt",
    "yolo11s.pt"
]


def models_page():

    st.header("Model management")

    with core.SessionLocal() as db:
        ms = db.query(M.AIModel).order_by(M.AIModel.id).all()

    st.dataframe(
        pd.DataFrame([
            {
                "id": m.id,
                "name": m.name,
                "version": m.version,
                "kind": m.kind,
                "active": m.is_active,
                "classes": len(m.classes) or "COCO"
            }
            for m in ms
        ]),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "The active model loads on first inference and applies to the whole app."
    )

    if U()["role"] != "admin":
        return st.info("Only administrators can change the active model.")

    ch = st.selectbox("Pretrained YOLO weights", BASES)

    if st.button("Activate", type="primary"):

        with core.SessionLocal() as db:

            m = db.query(M.AIModel).filter_by(
                path=ch
            ).first() or M.AIModel(
                name=ch,
                version="pretrained",
                kind="pretrained",
                path=ch
            )

            db.add(m)
            db.flush()

            db.query(M.AIModel).update({
                M.AIModel.is_active: False
            })

            m.is_active = True
            db.commit()

        set_detector(YoloDetector(ch))

        st.success(f"{ch} is now active")
        st.rerun()

    st.info(
        "Custom weight upload and dataset training are not in the "
        "Streamlit edition (Cloud has limited CPU/RAM/disk and no "
        "background workers). Use the FastAPI + React edition for those."
    )


def admin_page():

    st.header("Founder / Admin")

    if U()["role"] != "admin":
        return st.error("Admin only")

    st.markdown(
        '<div class="vx-card"><b>Founder:</b> Ritesh Kumar Singh · '
        '<b>Product:</b> VisionX AI · '
        '<b>Role:</b> Founder &amp; Developer</div>',
        unsafe_allow_html=True
    )

    with core.SessionLocal() as db:

        adm = db.get(M.User, U()["id"])
        s = core.admin_api.stats(db=db, _=adm)
        users = db.query(M.User).all()
        logs = core.admin_api.logs(limit=30, db=db, _=adm)

    c = st.columns(4)

    c[0].metric("Users", f'{s["active_users"]}/{s["users"]}')
    c[1].metric("Sessions", s["sessions"])
    c[2].metric("Alerts", s["alerts"])

    c[3].metric(
        "Storage",
        f'{sum(s["storage_bytes"].values()) / 1048576:.1f} MB'
    )

    st.subheader("Users")

    for u in users:

        a, b = st.columns([5, 1])

        a.write(
            f"{u.email} · {u.role} · "
            f"{'active' if u.is_active else 'disabled'}"
        )

        if u.role != "admin" and b.button(
            "Disable" if u.is_active else "Enable",
            key=f"u{u.id}"
        ):

            with core.SessionLocal() as db:

                x = db.get(M.User, u.id)
                x.is_active = not x.is_active
                db.commit()

            st.rerun()

    st.subheader("Data retention")

    d = st.number_input(
        "Delete sessions older than N days (0 = keep forever)",
        0,
        3650,
        s["retention_days"]
    )

    a, b = st.columns(2)

    if a.button("Save"):

        with core.SessionLocal() as db:

            core.admin_api.set_retention(
                days=int(d),
                db=db,
                u=db.get(M.User, U()["id"])
            )

            st.success("Saved")

    if b.button("Run cleanup now"):

        with core.SessionLocal() as db:

            st.success(
                core.admin_api.run_retention(
                    db=db,
                    u=db.get(M.User, U()["id"])
                )
            )

    st.subheader("Audit log")

    if logs:
        st.dataframe(logs, hide_index=True)
    else:
        st.write("No entries.")


def settings_page():

    st.header("Settings")

    st.subheader("Alert rules (count thresholds)")

    a, b, c, d = st.columns([2, 1, 1, 1])

    lab = a.text_input("Class or *", "person")
    n = b.number_input("Count ≥", 1, 10000, 5)
    sev = c.selectbox("Severity", ["medium", "low", "high"])

    d.write("")

    if d.button("Add rule", type="primary"):

        with core.SessionLocal() as db:

            db.add(
                M.AlertRule(
                    user_id=U()["id"],
                    label=lab,
                    min_count=int(n),
                    severity=sev
                )
            )

            db.commit()

        st.rerun()

    with core.SessionLocal() as db:
        rules = db.query(M.AlertRule).filter_by(
            user_id=U()["id"]
        ).all()

    if not rules:
        empty("🔔", "No alert rules yet.")

    for r in rules:

        x, y = st.columns([5, 1])

        x.write(f"{r.label} ≥ {r.min_count} · {r.severity}")

        if y.button("Delete", key=f"r{r.id}"):

            with core.SessionLocal() as db:
                db.delete(db.get(M.AlertRule, r.id))
                db.commit()

            st.rerun()

    st.caption("Each rule fires once per session. Email notifications are not implemented.")

    st.subheader("Privacy & data handling")

    st.markdown(
        "- Only process cameras you are authorized to use; "
        "no facial recognition or identity inference.\n"
        "- Live frames are processed in memory and discarded; "
        "video is not recorded.\n"
        "- Uploaded videos are deleted after processing; "
        "annotated outputs stay until admin retention cleanup."
    )


def about_page():

    st.header("About VisionX AI")

    st.subheader(
        "See More. Detect Smarter. Understand Everything."
    )

    st.write(
        "VisionX AI is a computer-vision platform for object detection, "
        "multi-object tracking, counting and zone monitoring, "
        "built on YOLO (Ultralytics), OpenCV and Streamlit."
    )

    st.markdown(
        '<div class="vx-card"><small>Founder</small><br>'
        '<b style="font-size:1.2rem">Ritesh Kumar Singh</b><br>'
        '<small>Founded &amp; Developed by Ritesh Kumar Singh</small>'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "No accuracy or speed figures are claimed without your own benchmarking."
    )
