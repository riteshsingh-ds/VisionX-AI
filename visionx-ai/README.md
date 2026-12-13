# VisionX AI
**See More. Detect Smarter. Understand Everything.**
Founded & Developed by Ritesh Kumar Singh

Stage 1 (backend core). Frontend is not built yet.

## Run
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env   # set JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD
export $(grep -v '^#' .env | xargs)
uvicorn app.main:app --reload      # docs: http://localhost:8000/docs
pytest -q                          # tests need no model weights
```
YOLO weights (`yolov8n.pt`) download automatically on first detection (internet needed once).

## Implemented (all covered by automated tests unless marked)
- Auth: JWT access + rotating refresh tokens, logout revoke, admin/user roles, env-based admin bootstrap, rate limit
- Image detection, background video processing (ByteTrack, frame skip, annotated MP4, unique IDs), live webcam WebSocket (measured FPS/latency)
- Line-crossing counter, polygon zones (stored normalized), zone-intrusion alerts, count-threshold alert rules + severity
- Cameras: add/edit/delete/test, encrypted credentials, server-side stream processing with reconnect (WebSocket)
- Models: registry, isolated validation of uploads (admin only), activate/delete; training: safe zip extraction, dataset validation, background subprocess, loss/mAP series, auto-registered models
- Analytics + charts, CSV/JSON/PDF reports, audit log, admin stats/users/logs/retention
- Frontend: 14 pages incl. Overview, Live, Image, Video, Cameras, Zones (drawing), Alerts, Analytics (Recharts), Models/Training, History, Settings, About, Admin

## NOT verified (needs your machine)
Real YOLO inference and training (no PyTorch in the build sandbox), real RTSP cameras, webcam + the UI in a real browser, mobile layout, screenshots,
performance/accuracy. The training worker and model validation code paths are untested end to end.

## Known limitations
- Live tracking state is global per model (one tracked stream at a time); active model is server-wide.
- In-memory rate limiter and sessions (single process). Tokens in WebSocket query strings can appear in logs.
- Count-rule alerts fire once per session. Email notifications: not implemented. Retention cleanup is manual (no scheduler).
- Tables are created with `create_all`; no Alembic migrations yet. For Postgres add `psycopg2-binary`.
- Sidebar has no separate "Object Tracking"/"Reports" pages: tracking lives in Live/Video, reports in History.
- Stream cameras accept rtsp/http(s) URLs only; a user can make the server connect to any host they enter (SSRF risk on shared deployments).

## Deploy
Backend: Render (`render.yaml`, Docker) with JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, CORS_ORIGINS, DATABASE_URL.
Frontend: Vercel, root `frontend/`, env `VITE_API_URL=https://<your-backend>`. See docs/PRIVACY.md.

---
# Streamlit edition (deploy on Streamlit Community Cloud)
Same detection engine, database models, zones, rules, counting and reports as the FastAPI edition (it imports `backend/app`), with a Streamlit UI.

## Run locally
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # set ADMIN_EMAIL / ADMIN_PASSWORD
streamlit run streamlit_app.py
pytest tests_streamlit -q
```
## Deploy to Streamlit Community Cloud
1. Push this repo to GitHub (weights, `data/`, secrets are git-ignored).
2. share.streamlit.io -> New app -> repo, branch, **Main file path: `streamlit_app.py`**.
3. Advanced settings -> Secrets: paste your values from `.streamlit/secrets.toml.example`. **Set `DATABASE_URL` to a Supabase/Postgres URL**, otherwise SQLite is erased on every restart.
4. `packages.txt` installs the system libraries OpenCV needs; `requirements.txt` installs everything else. First boot downloads PyTorch + YOLO weights (slow).

## Streamlit-edition features
Login/register (admin from secrets), Overview, Live Detection (WebRTC webcam + snapshot fallback, measured FPS/latency), Image Detection, Video Analysis
(background thread, progress bar, tracking, line counter, H.264 output), Restricted Zones (click-to-draw), Alerts + count rules, Analytics, History + CSV/JSON/PDF, Model selection (admin), Admin panel, About.

## Streamlit-edition limits (honest)
- **No RTSP/CCTV camera management**: Streamlit Cloud cannot reach cameras on your private network. Use the FastAPI edition, or run Streamlit on your own machine.
- **No custom weight upload or training**: Cloud has no GPU, ~1 GB RAM and no durable background workers. Use the FastAPI edition.
- **Live webcam** uses WebRTC; some networks need a TURN server. Cloud CPU inference will be slow: measure the FPS shown on screen, do not assume.
- Live tracking state is shared per process (one tracked stream at a time). Streamlit reruns the script on each interaction; long videos run in a background thread but die if the app restarts.
- If YOLO + PyTorch exceed the free tier's memory the app will crash on first detection; use `yolov8n.pt` and small videos.
- Verified here: 17 automated tests (login, registration, all pages' empty states, image/video/live services with a test-only detector) and a headless server boot. **Not verified**: real YOLO weights, WebRTC webcam in a browser, Streamlit Cloud deployment itself, mobile layout.
