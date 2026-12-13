
"""
VisionX AI - Streamlit Edition
Founded & Developed by Ritesh Kumar Singh

Run:
    streamlit run streamlit_app.py
"""

import streamlit as st

from vx import core, pages
from vx.ui import css, header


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
# GLOBAL UI + DATABASE INITIALIZATION
# --------------------------------------------------

css()
core.bootstrap()


# --------------------------------------------------
# LOGIN / REGISTRATION PAGE
# --------------------------------------------------

def auth():

    _, mid, _ = st.columns([1, 1.2, 1])

    with mid:

        st.markdown(
            """
            <div class="vx-brand"
                 style="font-size:2.2rem;text-align:center">
                👁️ VisionX AI
            </div>

            <p style="text-align:center;color:#94a3b8">
                See More. Detect Smarter. Understand Everything.
            </p>
            """,
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(
            ["Sign in", "Register"]
        )

        # ------------------------------
        # SIGN IN
        # ------------------------------

        with tab_login:

            email = st.text_input(
                "Email",
                key="login_email",
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password",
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

        # ------------------------------
        # REGISTER
        # ------------------------------

        with tab_register:

            name = st.text_input(
                "Full name",
                key="register_name",
            )

            email = st.text_input(
                "Email",
                key="register_email",
            )

            password = st.text_input(
                "Password (min 8 characters)",
                type="password",
                key="register_password",
            )

            if st.button(
                "Create account",
                use_container_width=True,
            ):

                error = core.register(
                    email,
                    password,
                    name,
                )

                if error:
                    st.error(error)
                else:
                    st.rerun()

        st.markdown(
            """
            <p class="vx-foot" style="text-align:center">
                Founded &amp; Developed by
                Ritesh Kumar Singh
            </p>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# AUTHENTICATION CHECK
# --------------------------------------------------

if not core.user():

    login_page = st.Page(
        auth,
        title="Sign in",
        url_path="login",
    )

    st.navigation(
        [login_page],
        position="hidden",
    ).run()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

else:

    user = core.user()
    is_admin = user["role"] == "admin"

    # ------------------------------
    # APPLICATION NAVIGATION
    # ------------------------------

    P = st.Page

    pages_list = [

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

    # ------------------------------
    # ADMIN-ONLY NAVIGATION
    # ------------------------------

    if is_admin:

        pages_list.append(
            P(
                pages.admin_page,
                title="Founder / Admin",
                icon="🛠️",
                url_path="admin",
            )
        )

    # ------------------------------
    # SIDEBAR BRANDING
    # ------------------------------

    with st.sidebar:

        st.markdown(
            """
            <div class="vx-sidebar-brand">

                <div class="vx-brand">
                    👁️ VisionX AI
                </div>

                <div class="vx-sidebar-sub">
                    VISION INTELLIGENCE
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    # ------------------------------
    # NAVIGATION
    # ------------------------------

    pg = st.navigation(pages_list)

    # ------------------------------
    # SIDEBAR ACCOUNT SECTION
    # ------------------------------

    with st.sidebar:

        st.divider()

        st.caption(
            f'{user["email"]}'
            f'{" · admin" if is_admin else ""}'
        )

        if st.button(
            "🚪 Sign out",
            use_container_width=True,
        ):

            st.session_state.clear()
            st.rerun()

        # ------------------------------
        # DATABASE WARNING
        # ------------------------------

        if core.cfg.database_url.startswith("sqlite"):

            st.warning(
                "SQLite on Streamlit Cloud is erased "
                "on restart. Set DATABASE_URL "
                "(e.g. Supabase) in secrets for persistence.",
                icon="⚠️",
            )

        # ------------------------------
        # FOOTER
        # ------------------------------

        st.markdown(
            """
            <div class="vx-foot"
                 style="text-align:center;padding:12px 0">
                Founded &amp; Developed by<br>
                <b>Ritesh Kumar Singh</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ------------------------------
    # MAIN HEADER + FEATURE TICKER
    # ------------------------------

    header()

    # ------------------------------
    # RUN SELECTED PAGE
    # ------------------------------

    pg.run()
