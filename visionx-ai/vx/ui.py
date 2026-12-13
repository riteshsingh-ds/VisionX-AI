
import streamlit as st

CSS = """<style>

/* ==========================================
   VISIONX AI - PREMIUM DARK UI
========================================== */

.stApp {
    background:
        radial-gradient(ellipse at 12% 0%, rgba(79,140,255,.18), transparent 43%),
        radial-gradient(ellipse at 92% 100%, rgba(139,92,246,.16), transparent 45%),
        #050816;
}

/* Glass cards and metrics */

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

/* ==========================================
   SIDEBAR DESIGN
========================================== */

[data-testid="stSidebar"] {
    background:
        radial-gradient(ellipse at top left, rgba(37,99,235,.19), transparent 50%),
        linear-gradient(180deg, #09112a, #080c1d 75%, #050816);
    border-right: 1px solid rgba(100,140,255,.25);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.15rem;
}

/* Sidebar brand */

.vx-sidebar-brand {
    position: relative;
    overflow: hidden;
    padding: 17px 13px;
    margin: 0 2px 18px;
    border-radius: 16px;
    border: 1px solid rgba(96,165,250,.35);
    background: linear-gradient(
        135deg,
        rgba(37,99,235,.22),
        rgba(124,58,237,.19),
        rgba(8,145,178,.12)
    );
    box-shadow: 0 0 22px rgba(59,130,246,.13);
}

.vx-sidebar-brand:after {
    content: "";
    position: absolute;
    width: 100px;
    height: 100px;
    right: -40px;
    top: -45px;
    background: #2563eb;
    filter: blur(45px);
    opacity: .45;
}

.vx-brand {
    position: relative;
    z-index: 1;
    font-size: 1.48rem;
    font-weight: 900;
    letter-spacing: .5px;
    background: linear-gradient(90deg,#60a5fa,#c4b5fd,#22d3ee);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.vx-sidebar-sub {
    position: relative;
    z-index: 1;
    color: #94a3b8;
    font-size: .65rem;
    letter-spacing: 1.8px;
    margin-top: 5px;
}

/* Sidebar navigation boxes */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding: .45rem .45rem .8rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
    position: relative;
    margin: .35rem .15rem;
    padding: .75rem .85rem;
    border: 1px solid rgba(148,163,184,.15);
    border-radius: 13px;
    background: linear-gradient(
        110deg,
        rgba(255,255,255,.045),
        rgba(255,255,255,.012)
    );
    color: #cbd5e1;
    transition:
        transform .25s ease,
        border-color .25s ease,
        background .25s ease,
        box-shadow .25s ease;
}

/* Navigation hover */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
    transform: translateX(5px);
    color: #ffffff;
    border-color: rgba(56,189,248,.75);
    background: linear-gradient(
        100deg,
        rgba(59,130,246,.23),
        rgba(139,92,246,.20)
    );
    box-shadow:
        0 0 12px rgba(59,130,246,.18),
        inset 0 0 12px rgba(59,130,246,.06);
}

/* Active navigation */

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
    color: #ffffff;
    border-color: rgba(96,165,250,.85);
    background: linear-gradient(
        105deg,
        rgba(37,99,235,.36),
        rgba(124,58,237,.30)
    );
    box-shadow:
        inset 4px 0 0 #60a5fa,
        0 0 19px rgba(79,140,255,.22);
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a p {
    font-weight: 650;
}

/* Sidebar divider */

[data-testid="stSidebar"] hr {
    border-color: rgba(148,163,184,.16);
}

/* ==========================================
   TOP HEADER
========================================== */

.vx-top-header {
    position: relative;
    overflow: hidden;
    margin: 0 0 1.35rem;
    padding: 18px 21px 14px;
    border: 1px solid rgba(96,165,250,.35);
    border-radius: 18px;
    background: linear-gradient(
        105deg,
        rgba(12,25,58,.96),
        rgba(32,20,67,.92),
        rgba(8,35,54,.94)
    );
    box-shadow:
        0 8px 34px rgba(0,0,0,.24),
        0 0 22px rgba(59,130,246,.13);
}

.vx-top-header:before {
    content: "";
    position: absolute;
    inset: -2px;
    pointer-events: none;
    border-radius: 18px;
    background: linear-gradient(
        110deg,
        transparent 15%,
        rgba(96,165,250,.20),
        transparent 48%,
        rgba(167,139,250,.17),
        transparent 80%
    );
    background-size: 220% 100%;
    animation: vxGlow 7s linear infinite;
}

.vx-header-row {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
}

.vx-header-title {
    font-size: clamp(1.35rem,2.5vw,1.9rem);
    font-weight: 900;
    letter-spacing: .5px;
    color: #f8fafc;
}

.vx-header-title span {
    background: linear-gradient(
        90deg,
        #60a5fa,
        #c4b5fd,
        #67e8f9
    );
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.vx-header-tag {
    color: #a5b4fc;
    font-size: .68rem;
    font-weight: 750;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* ==========================================
   MOVING FEATURE STRIP
========================================== */

.vx-marquee {
    position: relative;
    overflow: hidden;
    white-space: nowrap;
    margin-top: 12px;
    padding: 10px 0 3px;
    border-top: 1px solid rgba(148,163,184,.17);
}

.vx-marquee-track {
    display: flex;
    align-items: center;
    width: max-content;
    animation: vxTicker 30s linear infinite;
}

.vx-marquee:hover .vx-marquee-track {
    animation-play-state: paused;
}

.vx-marquee-group {
    display: flex;
    align-items: center;
    gap: 35px;
    padding-right: 35px;
}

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

@keyframes vxTicker {
    from {
        transform: translateX(0);
    }
    to {
        transform: translateX(-50%);
    }
}

@keyframes vxGlow {
    from {
        background-position: 200% 0;
    }
    to {
        background-position: -20% 0;
    }
}

/* ==========================================
   BUTTONS
========================================== */

.stButton > button,
.stDownloadButton > button {
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,.15);
    transition: all .22s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    border-color: rgba(96,165,250,.8);
    box-shadow: 0 0 17px rgba(79,140,255,.22);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    border: 0;
    box-shadow: 0 0 18px rgba(79,140,255,.32);
}

/* ==========================================
   FEATURE CARDS
========================================== */

.vx-feature-card {
    padding: 19px 14px;
    min-height: 115px;
    text-align: center;
    border-radius: 15px;
    background: linear-gradient(
        145deg,
        rgba(18,35,70,.95),
        rgba(8,17,38,.95)
    );
    border: 1px solid rgba(80,150,255,.3);
    transition: all .3s ease;
}

.vx-feature-card:hover {
    transform: translateY(-5px);
    border-color: #19caff;
    box-shadow: 0 0 22px rgba(0,170,255,.3);
}

/* Empty state */

.vx-empty {
    text-align: center;
    padding: 2.2rem 1rem;
    color: #94a3b8;
}

.vx-empty .i {
    font-size: 2.2rem;
}

.vx-foot {
    color: #64748b;
    font-size: .72rem;
}

/* ==========================================
   MOBILE RESPONSIVE
========================================== */

@media(max-width:640px) {

    .vx-top-header {
        padding: 14px 14px 11px;
        border-radius: 14px;
    }

    .vx-header-tag {
        font-size: .59rem;
        letter-spacing: 1.3px;
    }

    .vx-marquee-item {
        font-size: .70rem;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        padding: .62rem .68rem;
    }
}

/* Accessibility */

@media(prefers-reduced-motion:reduce) {

    .vx-top-header:before,
    .vx-marquee-track {
        animation: none;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        transition: none;
    }
}

</style>"""


# ==========================================
# APPLY CSS
# ==========================================

def css():
    st.markdown(CSS, unsafe_allow_html=True)


# ==========================================
# SIDEBAR BRAND
# ==========================================

def sidebar_brand():
    st.sidebar.markdown("""
    <div class="vx-sidebar-brand">
        <div class="vx-brand">👁️ VISIONX AI</div>
        <div class="vx-sidebar-sub">
            COMPUTER VISION INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# TOP HEADER
# ==========================================

def header():

    st.markdown("""
    <section class="vx-top-header">

        <div class="vx-header-row">

            <div>
                <div class="vx-header-tag">
                    Computer Vision Intelligence Platform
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
                        <b>✦</b> REAL-TIME OBJECT DETECTION
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> YOLO-POWERED AI
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> MULTI-OBJECT TRACKING
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> SMART ALERTS & ZONE MONITORING
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> ANALYTICS & REPORTS
                    </span>

                </div>

                <div class="vx-marquee-group" aria-hidden="true">

                    <span class="vx-marquee-item">
                        <b>✦</b> REAL-TIME OBJECT DETECTION
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> YOLO-POWERED AI
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> MULTI-OBJECT TRACKING
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> SMART ALERTS & ZONE MONITORING
                    </span>

                    <span class="vx-marquee-item">
                        <b>✦</b> ANALYTICS & REPORTS
                    </span>

                </div>

            </div>

        </div>

    </section>
    """, unsafe_allow_html=True)


# ==========================================
# EMPTY STATE
# ==========================================

def empty(icon: str, text: str):

    st.markdown(
        f'''
        <div class="vx-card vx-empty">
            <div class="i">{icon}</div>
            <div>{text}</div>
        </div>
        ''',
        unsafe_allow_html=True
    )


# ==========================================
# STATUS PILL
# ==========================================

def pill(text: str, tone="gray"):

    colors = {
        "green": "#34d399",
        "red": "#f87171",
        "amber": "#fbbf24",
        "blue": "#60a5fa",
        "gray": "#94a3b8"
    }

    color = colors.get(tone, colors["gray"])

    return (
        f'<span style="color:{color};'
        f'background:{color}22;'
        f'border:1px solid {color}55;'
        f'padding:3px 10px;'
        f'border-radius:99px;'
        f'font-size:.75rem;'
        f'font-weight:700;">'
        f'{text}</span>'
    )


# ==========================================
# ALERT SEVERITY
# ==========================================

def sev_tone(s: str):

    return {
        "high": "red",
        "medium": "amber",
        "low": "blue"
    }.get(s, "gray")
