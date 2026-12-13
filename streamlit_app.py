"""VisionX AI - Streamlit edition. Founded & Developed by Ritesh Kumar Singh. Run: streamlit run streamlit_app.py"""
import streamlit as st
st.set_page_config(page_title="VisionX AI", page_icon="👁️", layout="wide")
from vx import core, pages
from vx.ui import css, header
css(); core.bootstrap()

def auth():
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.markdown('<div class="vx-brand" style="font-size:2.2rem;text-align:center">VisionX AI</div><p style="text-align:center;color:#94a3b8">See More. Detect Smarter. Understand Everything.</p>', unsafe_allow_html=True)
        t1, t2 = st.tabs(["Sign in", "Register"])
        with t1:
            e = st.text_input("Email", key="le"); p = st.text_input("Password", type="password", key="lp")
            if st.button("Sign in", type="primary", use_container_width=True):
                err = core.login(e, p)
                st.rerun() if not err else st.error(err)
        with t2:
            n = st.text_input("Full name", key="rn"); e2 = st.text_input("Email", key="re"); p2 = st.text_input("Password (min 8 characters)", type="password", key="rp")
            if st.button("Create account", use_container_width=True):
                err = core.register(e2, p2, n)
                st.rerun() if not err else st.error(err)
        st.markdown('<p class="vx-foot" style="text-align:center">Founded &amp; Developed by Ritesh Kumar Singh</p>', unsafe_allow_html=True)

if not core.user():
    st.navigation([st.Page(auth, title="Sign in", url_path="login")], position="hidden").run()
else:
    P = st.Page; admin = core.user()["role"] == "admin"
    items = [P(pages.overview, title="Overview", icon="📊", url_path="overview", default=True), P(pages.live_page, title="Live Detection", icon="📷", url_path="live"),
             P(pages.image_page, title="Image Detection", icon="🖼️", url_path="image"), P(pages.video_page, title="Video Analysis", icon="🎬", url_path="video"),
             P(pages.zones_page, title="Restricted Zones", icon="🛡️", url_path="zones"), P(pages.alerts_page, title="Alerts Center", icon="🔔", url_path="alerts"),
             P(pages.analytics_page, title="Analytics", icon="📈", url_path="analytics"), P(pages.models_page, title="Model Management", icon="🧠", url_path="models"),
             P(pages.history_page, title="History & Reports", icon="🗂️", url_path="history"), P(pages.settings_page, title="Settings", icon="⚙️", url_path="settings"),
             P(pages.about_page, title="About VisionX AI", icon="ℹ️", url_path="about")]
    if admin: items.append(P(pages.admin_page, title="Founder / Admin", icon="🛠️", url_path="admin"))
    with st.sidebar:
        st.markdown('<div class="vx-sidebar-brand"><div class="vx-brand">👁️ VisionX AI</div><div class="vx-sidebar-sub">VISION INTELLIGENCE</div></div>', unsafe_allow_html=True)
    pg = st.navigation(items)
    with st.sidebar:
        st.caption(f'{core.user()["email"]}{" · admin" if admin else ""}')
        if st.button("Sign out", use_container_width=True): st.session_state.clear(); st.rerun()
        if core.cfg.database_url.startswith("sqlite"): st.warning("SQLite on Streamlit Cloud is erased on restart. Set DATABASE_URL (e.g. Supabase) in secrets for persistence.", icon="⚠️")
        st.markdown('<p class="vx-foot">Founded &amp; Developed by<br>Ritesh Kumar Singh</p>', unsafe_allow_html=True)
    header()
    pg.run()
