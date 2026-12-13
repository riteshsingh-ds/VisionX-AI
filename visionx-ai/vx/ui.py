
import streamlit as st


# ==========================================================
# VISIONX AI - COMPLETE UI DESIGN
# ==========================================================

CSS = """
<style>

/* --------------------------------------------------
   MAIN APPLICATION BACKGROUND
-------------------------------------------------- */

.stApp {
    background:
        radial-gradient(
            ellipse at 12% 0%,
            rgba(79,140,255,.18),
            transparent 43%
        ),
        radial-gradient(
            ellipse at 92% 100%,
            rgba(139,92,246,.16),
            transparent 45%
        ),
        #050816;
}

/* --------------------------------------------------
   GLASS CARDS
-------------------------------------------------- */

[data-testid="stMetric"],
[data-testid="stExpander"],
.vx-card {

    background: rgba(255,255,255,.045);

    border: 1px solid rgba(255,255,255,.10);

    border-radius: 16px;

    padding: 14px;

    backdrop-filter: blur(14px);

    box-shadow: 0 8px 32px rgba(0,0,0,.30);
}


/* --------------------------------------------------
   SIDEBAR DESIGN
-------------------------------------------------- */

[data-testid="stSidebar"] {

    background:
        linear-gradient(
            180deg,
            rgba(9,17,42,.98),
            rgba(8,12,29,.98)
        );

    border-right: 1px solid rgba(100,140,255,.20);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.15rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding: .45rem .45rem .8rem;
}


/* Sidebar boxed navigation buttons */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {

    position: relative;

    margin: .30rem .15rem;

    padding: .68rem .78rem;

    border: 1px solid rgba(148,163,184,.13);

    border-radius: 12px;

    background:
        linear-gradient(
            110deg,
            rgba(255,255,255,.035),
            rgba(255,255,255,.012)
        );

    color: #cbd5e1;

    transition:
        transform .22s ease,
        border-color .22s ease,
        background .22s ease,
        box-shadow .22s ease;
}


/* Sidebar hover animation */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {

    transform: translateX(4px);

    color: #ffffff;

    border-color: rgba(56,189,248,.62);

    background:
        linear-gradient(
            100deg,
            rgba(59,130,246,.18),
            rgba(139,92,246,.15)
        );

    box-shadow: 0 0 16px rgba(59,130,246,.16);
}


/* Active navigation item */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {

    color: #ffffff;

    border-color: rgba(96,165,250,.72);

    background:
        linear-gradient(
            105deg,
            rgba(37,99,235,.30),
            rgba(124,58,237,.25)
        );

    box-shadow:
        inset 3px 0 0 #60a5fa,
        0 0 18px rgba(79,140,255,.16);
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a p {
    font-weight: 600;
}


/* --------------------------------------------------
   BRAND DESIGN
-------------------------------------------------- */

.vx-brand {

    font-size: 1.48rem;

    font-weight: 850;

    letter-spacing: .3px;

    background:
        linear-gradient(
            90deg,
            #60a5fa,
            #a78bfa,
            #22d3ee
        );

    -webkit-background-clip: text;

    background-clip: text;

    color: transparent;

    text-shadow: 0 0 22px rgba(96,165,250,.18);
}


.vx-sidebar-brand {

    padding: 14px 12px;

    margin: 0 2px 14px;

    border-radius: 15px;

    border: 1px solid rgba(96,165,250,.28);

    background:
        linear-gradient(
            135deg,
            rgba(37,99,235,.15),
            rgba(124,58,237,.12)
        );

    box-shadow: 0 0 22px rgba(59,130,246,.10);
}


.vx-sidebar-sub {

    color: #94a3b8;

    font-size: .68rem;

    letter-spacing: 1.6px;

    margin-top: 3px;
}


/* --------------------------------------------------
   MAIN TOP HEADER
-------------------------------------------------- */

.vx-top-header {

    position: relative;

    overflow: hidden;

    margin: 0 0 1.35rem;

    padding: 18px 22px 14px;

    border: 1px solid rgba(96,165,250,.35);

    border-radius: 18px;

    background:
        linear-gradient(
            105deg,
            rgba(12,25,58,.96),
            rgba(32,20,67,.92),
            rgba(8,35,54,.96)
        );

    box-shadow:
        0 8px 34px rgba(0,0,0,.24),
        0 0 22px rgba(59,130,246,.15);
}


/* Animated header light */

.vx-top-header:before {

    content: "";

    position: absolute;

    inset: -2px;

    pointer-events: none;

    border-radius: 18px;

    background:
        linear-gradient(
            110deg,
            transparent 15%,
            rgba(96,165,250,.18),
            transparent 48%,
            rgba(167,139,250,.16),
            transparent 80%
        );

    background-size: 220% 100%;

    animation: vxGlow 7s linear infinite;
}


/* Header row */

.vx-header-row {

    position: relative;

    display: flex;

    align-items: center;

    justify-content: space-between;

    gap: 12px;

    flex-wrap: wrap;
}


/* Header title */

.vx-header-title {

    font-size: clamp(1.35rem, 2.5vw, 1.9rem);

    font-weight: 850;

    letter-spacing: .5px;

    color: #f8fafc;
}


.vx-header-title span {

    background:
        linear-gradient(
            90deg,
            #60a5fa,
            #c4b5fd,
            #67e8f9
        );

    -webkit-background-clip: text;

    background-clip: text;

    color: transparent;
}


/* Header small tags */

.vx-header-tag {

    color: #a5b4fc;

    font-size: .68rem;

    font-weight: 700;

    letter-spacing: 2px;

    text-transform: uppercase;
}


/* --------------------------------------------------
   CONTINUOUS SCROLLING FEATURE STRIP
-------------------------------------------------- */

.vx-marquee {

    position: relative;

    overflow: hidden;

    white-space: nowrap;

    margin-top: 12px;

    padding: 11px 0 5px;

    border-top: 1px solid rgba(148,163,184,.15);
}


/* Moving track */

.vx-marquee-track {

    display: flex;

    width: max-content;

    animation: vxTicker 28s linear infinite;
}


/* Repeated groups */

.vx-marquee-group {

    display: flex;

    align-items: center;

    flex-shrink: 0;

    gap: 34px;

    padding-right: 34px;
}


/* Individual feature text */

.vx-marquee-item {

    color: #cbd5e1;

    font-size: .78rem;

    font-weight: 700;

    letter-spacing: .55px;
}


.vx-marquee-item b {

    color: #67e8f9;

    font-weight: 900;

    margin-right: 7px;
}


/* Pause ticker on hover */

.vx-marquee:hover .vx-marquee-track {

    animation-play-state: paused;
}


/* Left-to-right continuous loop */

@keyframes vxTicker {

    from {
        transform: translateX(0);
    }

    to {
        transform: translateX(-50%);
    }
}


/* Header glow animation */

@keyframes vxGlow {

    from {
        background-position: 200% 0;
    }

    to {
        background-position: -20% 0;
    }
}


/* --------------------------------------------------
   BUTTON DESIGN
-------------------------------------------------- */

.stButton > button,
.stDownloadButton > button {

    border-radius: 12px;

    border: 1px solid rgba(255,255,255,.14);

    transition: all .2s ease;
}


.stButton > button:hover,
.stDownloadButton > button:hover {

    border-color: rgba(96,165,250,.7);

    box-shadow: 0 0 16px rgba(79,140,255,.16);
}


.stButton > button[kind="primary"] {

    background:
        linear-gradient(
            90deg,
            #2563eb,
            #7c3aed
        );

    border: 0;

    box-shadow: 0 0 18px rgba(79,140,255,.32);
}


/* --------------------------------------------------
   EMPTY STATE
-------------------------------------------------- */

.vx-empty {

    text-align: center;

    padding: 2.2rem 1rem;

    color: #94a3b8;
}


.vx-empty .i {
    font-size: 2.2rem;
}


/* Footer */

.vx-foot {

    color: #64748b;

    font-size: .72rem;
}


/* --------------------------------------------------
   MOBILE RESPONSIVE DESIGN
-------------------------------------------------- */

@media(max-width: 640px) {

    .vx-top-header {

        padding: 13px 14px 10px;

        border-radius: 14px;
    }

    .vx-header-tag {

        font-size: .59rem;

        letter-spacing: 1.3px;
    }

    .vx-header-title {
        font-size: 1.4rem;
    }

    .vx-marquee-item {
        font-size: .70rem;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        padding: .58rem .65rem;
    }
}


/* Accessibility: reduced motion */

@media(prefers-reduced-motion: reduce) {

    .vx-top-header:before,
    .vx-marquee-track {
        animation: none;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        transition: none;
    }
}

</style>
"""


# ==========================================================
# APPLY CSS
# ==========================================================

def css():
    st.markdown(CSS, unsafe_allow_html=True)


# ==========================================================
# MAIN HEADER
# ==========================================================

def header():

    st.html("""
    <section class="vx-top-header">

        <div class="vx-header-row">

            <div>

                <div class="vx-header-tag">
                    COMPUTER VISION INTELLIGENCE PLATFORM
                </div>

                <div class="vx-header-title">
                    👁️ <span>VisionX AI</span>
                </div>

            </div>

            <div class="vx-header-tag">
                SEE MORE · DETECT SMARTER
            </div>

        </div>


        <div class="vx-marquee">

            <div class="vx-marquee-track">

                <div class="vx-marquee-group">

                    <span class="vx-marquee-item">
                        <b>⚡</b> REAL-TIME OBJECT DETECTION
                    </span>

                    <span class="vx-marquee-item">
                        <b>🎯</b> MULTI-OBJECT TRACKING
                    </span>

                    <span class="vx-marquee-item">
                        <b>🧠</b> YOLO-POWERED AI
                    </span>

                    <span class="vx-marquee-item">
                        <b>🛡️</b> RESTRICTED ZONE MONITORING
                    </span>

                    <span class="vx-marquee-item">
                        <b>📊</b> SMART ANALYTICS & REPORTS
                    </span>

                </div>


                <div class="vx-marquee-group" aria-hidden="true">

                    <span class="vx-marquee-item">
                        <b>⚡</b> REAL-TIME OBJECT DETECTION
                    </span>

                    <span class="vx-marquee-item">
                        <b>🎯</b> MULTI-OBJECT TRACKING
                    </span>

                    <span class="vx-marquee-item">
                        <b>🧠</b> YOLO-POWERED AI
                    </span>

                    <span class="vx-marquee-item">
                        <b>🛡️</b> RESTRICTED ZONE MONITORING
                    </span>

                    <span class="vx-marquee-item">
                        <b>📊</b> SMART ANALYTICS & REPORTS
                    </span>

                </div>

            </div>

        </div>

    </section>
    """)


# ==========================================================
# EMPTY STATE HELPER
# ==========================================================

def empty(icon: str, text: str):

    st.markdown(
        f"""
        <div class="vx-card vx-empty">

            <div class="i">{icon}</div>

            <div>{text}</div>

        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================================
# STATUS PILL HELPER
# ==========================================================

def pill(text: str, tone="gray"):

    colors = {

        "green": "#34d399",

        "red": "#f87171",

        "amber": "#fbbf24",

        "blue": "#60a5fa",

        "gray": "#94a3b8",

    }

    color = colors.get(tone, colors["gray"])

    return (
        f'<span style="color:{color};'
        f'background:{color}22;'
        f'padding:2px 10px;'
        f'border-radius:99px;'
        f'font-size:.75rem">'
        f'{text}</span>'
    )


# ==========================================================
# SEVERITY COLOR HELPER
# ==========================================================

def sev_tone(s: str):

    return {
        "high": "red",
        "medium": "amber",
    }.get(s, "blue")
