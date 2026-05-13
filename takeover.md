# CoviDoc — Developer Takeover Guide

## What This Project Is

CoviDoc is an AI-powered COVID-19 detection and medical consultation management system. Doctors upload chest X-ray images, a custom deep learning model (COVIDNext50) classifies them, GradCAM highlights the regions that influenced the decision, and Google Gemini provides additional clinical insights. Consultations are saved, viewable as PDFs, and tracked per patient.

**Three user roles:** System Admin, Doctor, Patient.

---

## Architecture Overview

```
Browser (React)  ←→  Flask API  ←→  SQLite DB
                          ↓
               PyTorch ML Models (COVIDNext50)
                          ↓
               Google Gemini API (LLM insights)
                          ↓
               Google Cloud Storage (X-ray files)
```

| Layer       | Tech                                  | Location              |
|-------------|---------------------------------------|-----------------------|
| Frontend    | React 18 + Vite + TypeScript + Tailwind | `frontend/`         |
| Backend     | Flask 3.0 (Python 3.11)               | `server/`             |
| Database    | SQLite + SQLAlchemy ORM               | `server/instance/`    |
| ML Models   | PyTorch + PyLightning                 | `server/app/ml_models/` |
| LLM         | LangChain + Google Gemini             | via API key in `.env` |
| Vector DB   | ChromaDB                              | `server/app/machine_learning/chromaDB/` |
| Storage     | Google Cloud Storage                  | via GCP service key   |

---

## Directory Map

```
CoviDoc/
├── frontend/                  React app (Vite)
│   ├── src/
│   │   ├── index.jsx          App root
│   │   ├── Components/        All UI components (100+ files)
│   │   │   ├── Authentication/  AuthContext, PrivateRoute
│   │   │   ├── Doctor/          Consultation create/view, Analytics
│   │   │   ├── Patient/         View consultations, account
│   │   │   ├── SystemAdmin/     Doctor/Patient management
│   │   │   └── Landing/         Public-facing pages
│   │   └── Pages/             Page-level route components
│   ├── vite.config.ts         API proxy → localhost:5000
│   └── package.json
│
├── server/                    Flask backend
│   ├── application.py         Entry point (flask run / python application.py)
│   ├── config.py              Loads .env config
│   ├── .env                   ← ALL secrets live here
│   ├── requirements.txt       Python deps
│   ├── app/
│   │   ├── __init__.py        App factory, blueprint registration, DB init
│   │   ├── extensions.py      bcrypt, JWT, Flask-Mail setup
│   │   ├── routes.py          /api/test, /api/uploads, /api/site-map
│   │   ├── model_loader.py    Loads .pth files on startup
│   │   ├── model/             SQLAlchemy ORM models
│   │   │   ├── Doctor.py
│   │   │   ├── Patient.py
│   │   │   ├── Consultation.py
│   │   │   └── SystemAdmin.py
│   │   ├── controller/        Route handlers
│   │   │   ├── authentication/  /api/authentication/*
│   │   │   ├── doctor/          /api/doctor/*
│   │   │   ├── patient/         /api/patient/*
│   │   │   └── systemAdmin/     /api/systemAdmin/*
│   │   └── machine_learning/
│   │       ├── classification_models/  Training code, dataset, COVIDNext50 arch
│   │       └── chromaDB/              Vector store for RAG
│   ├── app/ml_models/
│   │   ├── covidnext50_clf.pth        Type classifier (~100MB+, download from Discord)
│   │   └── covidnext50sev_clf.pth     Severity classifier (~100MB+)
│   └── instance/
│       └── database.db                Auto-created SQLite DB
│
├── Docker-compose.yaml        Production Docker setup
├── README.md                  Quick start
├── takeover.md                ← this file
├── PROGRESS.md                Feature/task tracker
├── start.bat                  One-click local start
└── stop.bat                   One-click local stop
```

---

## Local Setup (First Time)

### Prerequisites

| Tool | Version | Download |
|------|---------|----------|
| Node.js | 18+ | https://nodejs.org/en/download/prebuilt-installer |
| Python | 3.11 | via Miniconda recommended |
| Miniconda | latest | https://docs.anaconda.com/miniconda/miniconda-install/ |
| wkhtmltopdf | latest | https://wkhtmltopdf.org/downloads.html — install to `C:\Program Files\wkhtmltopdf` |

### Backend

```cmd
cd server

:: Create conda environment (only once)
conda create -p ./env python=3.11 -y
conda activate ./env

:: Install dependencies (only once)
pip install -r requirements.txt

:: Run
flask run
```

Backend runs at **http://localhost:5000**.

> **ML Models:** The `.pth` files are NOT in git. Download from the project Discord and place them at:
> - `server/app/ml_models/covidnext50_clf.pth`
> - `server/app/ml_models/covidnext50sev_clf.pth`

### Frontend

```cmd
cd frontend
npm install      :: only once
npm run dev
```

Frontend runs at **http://localhost:5173**.

### After Setup

Use `start.bat` and `stop.bat` for day-to-day running.

---

## Environment Variables (`server/.env`)

| Variable | Purpose |
|----------|---------|
| `FLASK_APP` | Flask entry point (`application.py`) |
| `SECRET_KEY` | Flask session signing key |
| `DATABASE_URL` | SQLite path (`sqlite:///database.db`) |
| `BUCKET_NAME` | GCS bucket for X-ray storage |
| `GOOGLE_APPLICATION_CREDENTIALS` | Absolute path to `servicekey_googlecloud.json` |
| `GEMINI_API_KEY` | Google Gemini API key for LLM insights |
| `WKHTML_PATH` | Path to wkhtmltopdf install dir |
| `COVIDNEXT50_MODEL_PATH` | Absolute path to type classifier `.pth` |
| `COVIDNEXT50SEV_MODEL_PATH` | Absolute path to severity classifier `.pth` |
| `MAIL_SERVER/PORT/USERNAME/PASSWORD` | Gmail SMTP for password reset emails |
| `CLIENT_SERVER_URL` | Frontend URL for redirect links in emails |

> If you move the project to a new machine, update the absolute paths in `.env`.

---

## API Endpoints

| Prefix | Blueprint | Purpose |
|--------|-----------|---------|
| `/api` | `routes.py` | Test ping, serve uploads, site map |
| `/api/authentication` | `authentication.py` | Login, signup, forgot/reset password |
| `/api/doctor` | `doctorRoutes.py` | Patient list, create consultation, predictions |
| `/api/patient` | `patientRoutes.py` | View consultation history and details |
| `/api/systemAdmin` | `systemAdminRoutes.py` | CRUD for doctors and patients |

All protected endpoints use JWT (`flask-jwt-extended`). Token expires after 1 hour.

---

## Default Admin Account

| Field | Value |
|-------|-------|
| Email | `admin@admin.com` |
| Password | `admin` |

Created automatically on first startup in `app/__init__.py`.

---

## ML Pipeline

1. Doctor uploads a chest X-ray image via the frontend.
2. Flask stores the image in Google Cloud Storage and locally under `server/uploads/`.
3. `model_loader.py` (loaded at startup) passes the image through **COVIDNext50** for type classification (COVID-19 / Normal / Viral Pneumonia).
4. A second pass through **COVIDNext50-Severity** estimates severity.
5. **GradCAM** generates a heatmap overlay image.
6. **LangChain + Gemini** queries the ChromaDB vector store for RAG context and returns clinical insights.
7. Results are stored in the `Consultation` table and rendered in the frontend.

---

## Database

SQLite file at `server/instance/database.db`. Auto-created on first run.

Tables (via SQLAlchemy):
- `doctor` — credentials, specialty, contact
- `patient` — credentials, demographics
- `consultation` — X-ray path, predictions, LLM output, timestamps
- `report` — generated PDF metadata
- `system_admin` — admin credentials

---

## Known Gotchas

- **Absolute paths in `.env`:** `GOOGLE_APPLICATION_CREDENTIALS`, `COVIDNEXT50_MODEL_PATH`, and `COVIDNEXT50SEV_MODEL_PATH` all use absolute Windows paths. Must be updated when the project moves machines.
- **ML models not in git:** Must be downloaded separately. App startup will fail if `.pth` files are missing.
- **wkhtmltopdf:** PDF export breaks silently if not installed at the path in `.env`.
- **GCS:** X-ray files are uploaded to Google Cloud Storage. Offline or without GCS credentials, upload will fail. The local `server/uploads/` is a fallback cache.
- **ChromaDB:** The vector store for RAG is pre-populated at `server/app/machine_learning/chromaDB/chroma.sqlite3`. If deleted, Gemini context will be empty.
- **CORS:** Vite proxies `/api/*` to `localhost:5000` in dev. In production (Docker), Nginx handles routing.

---

## Docker (Production)

```cmd
docker-compose up
```

- API: `http://localhost:5000`
- Client: `http://localhost:80`

The `docker-compose.yaml` mounts `server/instance/` for DB persistence and the GCP service key as a Docker secret.

---

## Key External Services

| Service | Used For | Credential Location |
|---------|---------|---------------------|
| Google Cloud Storage | Store X-ray images | `servicekey_googlecloud.json` + `BUCKET_NAME` |
| Google Gemini API | LLM clinical insights | `GEMINI_API_KEY` in `.env` |
| Gmail SMTP | Password reset emails | `MAIL_USERNAME/PASSWORD` in `.env` |
