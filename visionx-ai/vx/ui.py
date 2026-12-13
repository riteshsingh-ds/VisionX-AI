
import streamlit as st


# ==========================================================
# VISIONX AI - GLOBAL UI STYLING
# ==========================================================

CSS = """
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 12% 0%, rgba(79,140,255,.18), transparent 43%),
        radial-gradient(ellipse at 92% 100%, rgba(139,92,246,.16), transparent 45%),
        #050816;
}

/* Glass cards */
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

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #09112a, #080c1d);
    border-right: 1px solid rgba(100,140,255,.20);
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding: .45rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
    margin: .30rem .15rem;
    padding: .68rem .78rem;
    border: 1px solid rgba(148,163,184,.13);
    border-radius: 12px;
    background: rgba(255,255,255,.035);
    color: #cbd5e1;
    transition: all .22s ease;
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
    transform: translateX(4px);
    color: white;
    border-color: #38bdf8;
    background: linear-gradient(100deg,rgba(59,130,246,.18),rgba(139,92,246,.15));
    box-shadow: 0 0 16px rgba(59,130,246,.16);
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
    color: white;
    border-color: #60a5fa;
    background: linear-gradient(105deg,rgba(37,99,235,.30),rgba(124,58,237,.25));
    box-shadow: inset 3px 0 0 #60a5fa, 0 0 18px rgba(79,140,255,.16);
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] a p {
    font-weight: 600;
}

/* Brand */
.vx-brand {
    font-size: 1.48rem;
    font-weight: 850;
    letter-spacing: .3px;
    background: linear-gradient(90deg,#60a5fa,#a78bfa,#22d3ee);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.vx-sidebar-brand {
    padding: 14px 12px;
    margin: 0 2px 14px;
    border-radius: 15px;
    border: 1px solid rgba(96,165,250,.28);
    background: linear-gradient(135deg,rgba(37,99,235,.15),rgba(124,58,237,.12));
    box-shadow: 0 0 22px rgba(59,130,246,.10);
}

.vx-sidebar-sub {
    color: #94a3b8;
    font-size: .68rem;
    letter-spacing: 1.6px;
    margin-top: 3px;
}

/* Top header */
.vx-top-header {
    position: relative;
    overflow: hidden;
    margin: 0 0 1.35rem;
    padding: 16px 20px 13px;
    border: 1px solid rgba(96,165,250,.28);
    border-radius: 18px;
    background: linear-gradient(105deg,#0c193a,#201443,#082336);
    box-shadow: 0 8px 34px rgba(0,0,0,.24),0 0 22px rgba(59,130,246,.10);
}

.vx-top-header:before {
    content: "";
    position: absolute;
    inset: -2px;
    pointer-events: none;
    background: linear-gradient(110deg,transparent,rgba(96,165,250,.18),transparent,rgba(167,139,250,.15),transparent);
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
    font-size: clamp(1.25rem,2.5vw,1.8rem);
    font-weight: 850;
    color: #f8fafc;
}

.vx-header-title span {
    background: linear-gradient(90deg,#60a5fa,#c4b5fd,#67e8f9);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.vx-header-tag {
    color: #a5b4fc;
    font-size: .68rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* Moving ticker */
.vx-marquee {
    position: relative;
    overflow: hidden;
    white-space: nowrap;
    margin-top: 10px;
    padding: 8px 0 2px;
    border-top: 1px solid rgba(148,163,184,.15);
}

.vx-marquee-track {
    display: flex;
    width: max-content;
    animation: vxTicker 28s linear infinite;
}

.vx-marquee-group {
    display: flex;
    align-items: center;
    flex-shrink: 0;
    gap: 34px;
    padding-right: 34px;
}

.vx-marquee-item {
    color: #cbd5e1;
    font-size: .78rem;
    font-weight: 700;
    letter-spacing: .55px;
}

.vx-marquee-item b {
    color: #67e8f9;
    margin-right: 7px;
}

.vx-marquee:hover .vx-marquee-track {
    animation-play-state: paused;
}

@keyframes vxTicker {
    from { transform: translateX(0); }
    to { transform: translateX(-50%); }
}

@keyframes vxGlow {
    from { background-position: 200% 0; }
    to { background-position: -20% 0; }
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,.14);
    transition: all .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: #60a5fa;
    box-shadow: 0 0 16px rgba(79,140,255,.16);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    border: 0;
    box-shadow: 0 0 18px rgba(79,140,255,.32);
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

/* Mobile */
@media(max-width:640px) {
    .vx-top-header {
        padding: 13px 14px 10px;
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
        padding: .58rem .65rem;
    }
}

@media(prefers-reduced-motion:reduce) {
    .vx-top-header:before,
    .vx-marquee-track {
        animation: none;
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
                    <b>🛡️</b> SMART ALERTS & ZONE MONITORING
                </span>

                <span class="vx-marquee-item">
                    <b>📊</b> ANALYTICS & REPORTS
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
                    <b>🛡️</b> SMART ALERTS & ZONE MONITORING
                </span>

                <span class="vx-marquee-item">
                    <b>📊</b> ANALYTICS & REPORTS
                </span>

            </div>

        </div>

    </div>

</section>
""")


# ==========================================================
# EMPTY STATE - IMPORTANT HTML FIX
# ==========================================================

def empty(icon: str, text: str):

    st.html(f"""
<div class="vx-card vx-empty">

    <div class="i">{icon}</div>

    <div>{text}</div>

</div>
""")


# ==========================================================
# STATUS PILL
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
# SEVERITY COLOR
# ==========================================================

def sev_tone(s: str):

    return {
        "high": "red",
        "medium": "amber",
    }.get(s, "blue")
