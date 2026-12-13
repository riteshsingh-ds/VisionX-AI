import streamlit as st
CSS = """<style>
.stApp{background:radial-gradient(ellipse at 12% 0%,rgba(79,140,255,.16),transparent 45%),radial-gradient(ellipse at 92% 100%,rgba(139,92,246,.14),transparent 45%),#050816}
[data-testid="stMetric"],[data-testid="stExpander"],.vx-card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:14px;backdrop-filter:blur(14px);box-shadow:0 8px 32px rgba(0,0,0,.35)}
[data-testid="stSidebar"]{background:rgba(10,17,40,.85);border-right:1px solid rgba(255,255,255,.08)}
.stButton>button,.stDownloadButton>button{border-radius:12px;border:1px solid rgba(255,255,255,.12);transition:all .2s}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#4f8cff,#8b5cf6);border:0;box-shadow:0 0 18px rgba(79,140,255,.35)}
.vx-brand{font-size:1.4rem;font-weight:700;background:linear-gradient(90deg,#4f8cff,#8b5cf6);-webkit-background-clip:text;color:transparent}
.vx-empty{text-align:center;padding:2.2rem 1rem;color:#94a3b8}.vx-empty .i{font-size:2.2rem}
.vx-foot{color:#64748b;font-size:.72rem}
</style>"""
def css(): st.markdown(CSS, unsafe_allow_html=True)
def empty(icon: str, text: str):
    st.markdown(f'<div class="vx-card vx-empty"><div class="i">{icon}</div><div>{text}</div></div>', unsafe_allow_html=True)
def pill(text: str, tone="gray"):
    c = {"green": "#34d399", "red": "#f87171", "amber": "#fbbf24", "blue": "#60a5fa", "gray": "#94a3b8"}[tone]
    return f'<span style="color:{c};background:{c}22;padding:2px 10px;border-radius:99px;font-size:.75rem">{text}</span>'
def sev_tone(s: str): return {"high": "red", "medium": "amber"}.get(s, "blue")
