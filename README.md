# 👁️ VisionX AI
### See More. Detect Smarter. Understand Everything.

**An AI-powered Computer Vision Intelligence Platform for image analysis, video intelligence, real-time object detection, multi-object tracking, restricted-zone monitoring, and visual analytics.**

<p align="center">
  <strong>Founded & Developed by Ritesh Kumar Singh</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?logo=streamlit" alt="Streamlit">
  <img src="https://img.shields.io/badge/Computer%20Vision-AI-purple" alt="Computer Vision">
  <img src="https://img.shields.io/badge/YOLO-Object%20Detection-00FFFF" alt="YOLO">
  <img src="https://img.shields.io/badge/OpenCV-Image%20Processing-green?logo=opencv" alt="OpenCV">
  <img src="https://img.shields.io/badge/Status-Active-success" alt="Status">
</p>

---

## 🚀 Project Overview

VisionX AI is a computer vision intelligence platform designed to transform visual data into actionable information.

It combines object detection, video processing, tracking, zone monitoring, alert generation, and analytics in one application.

Instead of manually observing every image or video frame, VisionX AI uses computer vision models to identify objects, process visual information, monitor configured zones, and generate useful detection records.

The platform provides an interactive dashboard for users to upload media, analyze visual data, monitor live camera feeds, and review detection results.

### 🎯 Core Objectives

- Automate visual object detection.
- Enable real-time camera-based monitoring.
- Analyze images and video files.
- Track detected objects where supported by the detection pipeline.
- Monitor restricted zones.
- Generate alerts based on configured rules.
- Store detection sessions and historical records.
- Convert detection results into meaningful analytics.

---

## ✨ Key Features

### 1. 🖼️ Image Detection
- Upload images for AI-powered object detection.
- Identify supported object classes.
- Configure detection confidence and IoU thresholds.
- Generate annotated images.
- View detection summaries and results.

### 2. 🎬 Video Intelligence
- Upload video files for analysis.
- Process video frames using the detection pipeline.
- Configure frame skipping.
- Enable tracking where supported.
- Generate processed video outputs.
- Save detection sessions and results.

### 3. 📷 Live Camera Detection
- Browser-based live camera interface.
- Real-time frame processing using WebRTC.
- Display detection results.
- Track detection statistics such as FPS and latency.
- Monitor configured zones and detection rules.
- Save live detection sessions.

### 4. 🎯 Multi-Object Tracking
- Associate detected objects with tracking IDs when tracking is enabled and supported.
- Maintain unique tracked-object statistics.
- Support object movement monitoring.
- Provide useful tracking information for video analysis.

### 5. 🛡️ Restricted Zone Monitoring
- Configure restricted monitoring zones.
- Monitor detections inside configured zones.
- Generate zone-related alerts.
- Support severity-based alert classification.

### 6. 🔔 Smart Alerts Center
- View generated alerts.
- Monitor zone intrusion events.
- Monitor configured object-count threshold events.
- Review alert severity and event information.

### 7. 📊 Analytics Dashboard
- Review detection statistics.
- Analyze object-class counts.
- Monitor detection sessions.
- View performance-related metrics.
- Explore historical detection information.

### 8. 🗂️ History & Reports
- Maintain detection session history.
- Review previous analysis results.
- Access available detection records.
- Generate supported reports and exports.

### 9. 🧠 Model Management
- Manage available detection models through the model management interface.
- Ensure pretrained model availability through the backend model initialization process.

### 10. 🔐 Authentication & Administration
- User registration and sign-in.
- Password hashing and verification.
- Role-based user/admin access.
- Admin-only application section.
- Session-based authentication.

### 11. 🎨 Modern User Interface
- Dark glass-style interface.
- Neon-inspired visual design.
- Animated VisionX AI branding.
- Responsive layout for smaller screens.
- Animated feature ticker.
- Interactive navigation and dashboard components.

---

## 🏗️ System Architecture

VisionX AI follows a modular architecture that separates the user interface, application integration, backend services, detection engine, database, and stored media.

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[Authentication]
    B --> D[Application Pages]
    D --> E[Image Detection]
    D --> F[Video Analysis]
    D --> G[Live Camera]
    E --> H[Detection Engine]
    F --> H
    G --> H
    H --> I[YOLO / Detection Model]
    I --> J[OpenCV Processing]
    J --> K[Tracking and Zone Monitoring]
    K --> L[Events and Alerts]
    L --> M[Database]
    M --> N[History and Analytics]
    J --> O[Annotated Output Files]
```

### Processing Workflow

1. User signs in to the platform.
2. User selects an image, video, or live camera workflow.
3. The application sends visual frames to the detection engine.
4. The model identifies supported objects.
5. The pipeline processes detections and tracking information.
6. Zone monitoring and configured rules evaluate relevant detections.
7. Events, alerts, and session summaries are stored.
8. The interface displays annotated outputs and analytics.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application programming |
| Streamlit | Interactive web application |
| YOLO / Ultralytics | Object detection |
| OpenCV | Image and video processing |
| NumPy | Numerical operations |
| Streamlit-WebRTC | Live camera streaming |
| SQLAlchemy | Database ORM |
| SQLite | Local database option |
| PostgreSQL | Persistent database option |
| FastAPI | Backend API layer |
| Pydantic | Data validation |
| PyJWT | JWT-related security utilities |
| Bcrypt | Password hashing |
| Pandas | Data processing and analytics |
| ReportLab | PDF report generation |

---

## 📁 Project Structure

The project is organized into application, backend, UI, and data-related modules.

```text
VisionX-AI/
│
├── streamlit_app.py
├── requirements.txt
│
├── vx/
│   ├── __init__.py
│   ├── core.py
│   ├── pages.py
│   └── ui.py
│
├── backend/
│   └── app/
│       ├── api/
│       ├── core/
│       ├── database/
│       ├── models/
│       ├── schemas/
│       └── services/
│           ├── analytics/
│           └── detection/
│               ├── engine.py
│               └── pipeline.py
│
├── data/
│   ├── uploads/
│   └── outputs/
│
└── README.md
```

*Note: This is a logical overview of the principal modules. Additional files and folders may exist in the repository.*

---

## ⚙️ Installation & Local Setup

### Prerequisites

- Python 3.10 or compatible Python version.
- Git.
- VS Code or another Python IDE.
- Internet connection for initial dependency/model downloads.
- A compatible webcam for live camera functionality.

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd VisionX-AI
```

Replace the repository URL with your actual GitHub repository URL.

### Step 2: Create a virtual environment

**Windows PowerShell:**

```powershell
py -3.10 -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Configure the required application settings before running the project.

Example for local PowerShell:

```powershell
$env:JWT_SECRET="YOUR_SECURE_RANDOM_SECRET"
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD="YOUR_STRONG_ADMIN_PASSWORD"
$env:DATABASE_URL="sqlite:///visionx.db"
```

Optional configuration:

```powershell
$env:YOLO_MODEL="YOUR_CONFIGURED_MODEL"
```

Use the model value supported by your application configuration.

### Step 5: Start the application

```bash
streamlit run streamlit_app.py
```

Open the local URL displayed in the terminal.

---

## ☁️ Streamlit Community Cloud Deployment

VisionX AI can be deployed using Streamlit Community Cloud.

### Deployment Steps

1. Push the project repository to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select the VisionX AI repository.
5. Select `streamlit_app.py` as the entry point.
6. Configure application secrets.
7. Deploy the application.
8. Test authentication and detection workflows.

### Streamlit Secrets Configuration

Open the application's Secrets section and configure the following values:

```toml
JWT_SECRET = "YOUR_SECURE_RANDOM_SECRET"

ADMIN_EMAIL = "your-admin-email@example.com"

ADMIN_PASSWORD = "YOUR_STRONG_ADMIN_PASSWORD"

DATABASE_URL = "YOUR_POSTGRESQL_CONNECTION_STRING"
```

Add `YOLO_MODEL` or other optional settings only when required by your backend configuration.

**Important security practices:**

- Never commit passwords or API credentials to GitHub.
- Never expose your database connection string.
- Use a unique, strong JWT secret.
- Use a strong administrator password.
- Keep production credentials inside deployment secrets.

### Database Persistence

VisionX AI supports SQLite for local development and can use PostgreSQL for persistent deployment storage.

SQLite files on ephemeral cloud environments may be lost after restarts or redeployments.

For persistent cloud storage, configure a supported PostgreSQL database, such as Supabase PostgreSQL, using the correct connection string and driver.

---

## 🔐 Security Considerations

Security is an important part of the application architecture.

Implemented security-related components include:

- Password hashing and verification.
- User authentication.
- Active-user checks during login.
- Role-based admin access.
- Environment-based configuration.
- Session-based user information.

### Recommended Production Improvements

- Apply rate limiting to authentication endpoints.
- Add secure account recovery.
- Implement stronger session expiration and revocation.
- Validate uploaded file types and sizes.
- Restrict access to stored media.
- Add audit logging for administrator actions.
- Configure HTTPS for production.
- Apply database backups and retention policies.

---

## 📱 Mobile Compatibility

VisionX AI uses a responsive Streamlit interface.

The application can be opened from a mobile browser.

Live camera functionality depends on browser camera permissions, HTTPS deployment, device compatibility, and WebRTC support.

The availability and performance of detection depend on the device, model, network, and server resources.

---

## 📈 Performance & Reliability

The platform includes performance-related measurements and processing controls.

| Metric / Control | Purpose |
|---|---|
| FPS | Frames processed per second |
| Latency | Detection processing time |
| Confidence threshold | Controls detection confidence |
| IoU threshold | Controls overlap-related detection filtering |
| Frame skipping | Reduces video processing workload |
| Detection summaries | Provides object-count information |
| Session history | Records previous analysis sessions |

Actual performance depends on hardware, model selection, input resolution, and deployment resources.

---

## ⚠️ Current Limitations

- Live detection performance depends on available CPU/GPU resources.
- Browser camera access requires permission and compatible browser support.
- Large videos may require substantial processing time and storage.
- Model downloads may be required during initial setup.
- Cloud deployments have storage and resource limitations.
- Detection accuracy depends on the selected model and input quality.
- Persistent history requires correctly configured database storage.

---

## 🔮 Future Roadmap

Potential future improvements:

- [ ] Advanced object tracking and trajectory visualization.
- [ ] Custom-trained object detection models.
- [ ] Advanced anomaly detection.
- [ ] AI-based behavior analysis.
- [ ] Multi-camera monitoring.
- [ ] Advanced notification integrations.
- [ ] Real-time monitoring dashboard improvements.
- [ ] Enhanced reporting and scheduled exports.
- [ ] Model benchmarking and comparison.
- [ ] Edge-device deployment.
- [ ] Advanced user and permission management.
- [ ] Improved cloud storage and media retention controls.

---

## 🧪 Testing Checklist

Before a production release, verify:

- [ ] User registration works.
- [ ] User login works.
- [ ] Incorrect credentials are rejected.
- [ ] User/admin access restrictions work.
- [ ] Image detection produces valid results.
- [ ] Video processing works.
- [ ] Live camera permissions work.
- [ ] Tracking works when enabled.
- [ ] Restricted zones generate expected alerts.
- [ ] Analytics display stored records.
- [ ] History and report downloads work.
- [ ] Database records persist after restart.
- [ ] Mobile layout is usable.

---

## 👨‍💻 About the Developer

**Ritesh Kumar Singh**  
CSE (Data Science) Student | Computer Vision & AI Project Developer

VisionX AI represents a practical exploration of computer vision, artificial intelligence, Python development, backend integration, and real-world monitoring applications.

The goal is to build useful software that transforms AI concepts into working applications.

### Connect

- GitHub: [Add your GitHub Profile](YOUR_GITHUB_PROFILE_URL)
- LinkedIn: [Add your LinkedIn Profile](YOUR_LINKEDIN_PROFILE_URL)

---

## 📜 License

Choose and add an appropriate open-source license before publishing the project for reuse.

Until a license is added, all rights remain with the copyright holder.

---

<p align="center">
  <strong>VISIONX AI</strong>
  <br>
  See More. Detect Smarter. Understand Everything.
  <br><br>
  Built with Python, Computer Vision and AI.
  <br>
  <strong>Founded & Developed by Ritesh Kumar Singh</strong>
</p>
