
"""
VisionX AI - Streamlit edition.
Founded & Developed by Ritesh Kumar Singh.

Run:
    streamlit run streamlit_app.py
"""

import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VisionX AI",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# PROJECT IMPORTS
# --------------------------------------------------

from vx import core, pages
from vx.ui import css, header


# --------------------------------------------------
# INITIALIZATION
# --------------------------------------------------

css()
core.bootstrap()


# --------------------------------------------------
# AUTHENTICATION PAGE
# --------------------------------------------------

def auth():

    _, mid, _ = st.columns([1, 1.2, 1])

    with mid:

        st.markdown(
            """
            <div class="vx-brand"
                 style="font-size:2.2rem;text-align:center">
                VisionX AI
            </div>

            <p style="text-align:center;color:#94a3b8">
                See More. Detect Smarter. Understand Everything.
            </p>
            """,
            unsafe_allow_html=True,
        )

        t1, t2 = st.tabs(["Sign in", "Register"])

        # SIGN IN
        with t1:

            email = st.text_input("Email", key="le")
            password = st.text_input(
                "Password",
                type="password",
                key="lp",
            )

            if st.button(
                "Sign in",
                type="primary",
                use_container_width=True,
            ):

                error = core.login(email, password)

                if error:
                    st.error(error)
                else:
                    st.rerun()

        # REGISTER
        with t2:

            name = st.text_input("Full name", key="rn")
            email = st.text_input("Email", key="re")
            password = st.text_input(
                "Password (min 8 characters)",
                type="password",
                key="rp",
            )

            if st.button(
                "Create account",
                use_container_width=True,
            ):

                error = core.register(email, password, name)

                if error:
                    st.error(error)
                else:
                    st.rerun()

        st.markdown(
            """
            <p class="vx-foot" style="text-align:center">
                Founded &amp; Developed by Ritesh Kumar Singh
            </p>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# AUTHENTICATION CHECK
# --------------------------------------------------

if not core.user():

    st.navigation(
        [
            st.Page(
                auth,
                title="Sign in",
                url_path="login",
            )
        ],
        position="hidden",
    ).run()


# --------------------------------------------------
# AUTHENTICATED APPLICATION
# --------------------------------------------------

else:

    user = core.user()
    admin = user["role"] == "admin"

    # --------------------------------------------------
    # USER DISPLAY NAME
    # --------------------------------------------------

    display_name = (
        user.get("name")
        or user.get("full_name")
        or user.get("username")
        or user.get("display_name")
        or user.get("email", "User")
    )

    P = st.Page

    # --------------------------------------------------
    # APPLICATION NAVIGATION
    # --------------------------------------------------

    items = [

        P(
            pages.overview,
            title="Overview",
            icon="📊",
            url_path="overview",
            default=True,
        ),

        P(
            pages.live_page,
            title="Live Detection",
            icon="📷",
            url_path="live",
        ),

        P(
            pages.image_page,
            title="Image Detection",
            icon="🖼️",
            url_path="image",
        ),

        P(
            pages.video_page,
            title="Video Analysis",
            icon="🎬",
            url_path="video",
        ),

        P(
            pages.zones_page,
            title="Restricted Zones",
            icon="🛡️",
            url_path="zones",
        ),

        P(
            pages.alerts_page,
            title="Alerts Center",
            icon="🔔",
            url_path="alerts",
        ),

        P(
            pages.analytics_page,
            title="Analytics",
            icon="📈",
            url_path="analytics",
        ),

        P(
            pages.models_page,
            title="Model Management",
            icon="🧠",
            url_path="models",
        ),

        P(
            pages.history_page,
            title="History & Reports",
            icon="🗂️",
            url_path="history",
        ),

        P(
            pages.settings_page,
            title="Settings",
            icon="⚙️",
            url_path="settings",
        ),

        P(
            pages.about_page,
            title="About VisionX AI",
            icon="ℹ️",
            url_path="about",
        ),
    ]

    # ADMIN PAGE
    if admin:

        items.append(
            P(
                pages.admin_page,
                title="Founder / Admin",
                icon="🛠️",
                url_path="admin",
            )
        )

    # --------------------------------------------------
    # SIDEBAR BRAND
    # --------------------------------------------------

    with st.sidebar:

        st.html(
            """
            <div class="vx-sidebar-brand">

                <div class="vx-brand">
                    👁️ VisionX AI
                </div>

                <div class="vx-sidebar-sub">
                    VISION INTELLIGENCE
                </div>

            </div>
            """
        )

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    pg = st.navigation(items)

    # --------------------------------------------------
    # SIDEBAR USER INFORMATION
    # --------------------------------------------------

    with st.sidebar:

        st.markdown(
            f"👤 **{display_name}**"
            f"{' · admin' if admin else ''}"
        )

        # SIGN OUT
        if st.button(
            "Sign out",
            use_container_width=True,
        ):

            st.session_state.clear()
            st.rerun()

        # DATABASE WARNING
        if core.cfg.database_url.startswith("sqlite"):

            st.warning(
                "SQLite on Streamlit Cloud is erased on restart. "
                "Set DATABASE_URL (e.g. Supabase) in secrets "
                "for persistence.",
                icon="⚠️",
            )

        # FOUNDER FOOTER
        st.html(
            """
            <p class="vx-foot">
                Founded &amp; Developed by<br>
                Ritesh Kumar Singh
            </p>
            """
        )

    # --------------------------------------------------
    # MAIN HEADER
    # --------------------------------------------------

    header()

    # --------------------------------------------------
    # RUN SELECTED PAGE
    # --------------------------------------------------

    pg.run()
