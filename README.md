# 🤖 AI Resume Analyzer

> An intelligent, full-stack resume evaluation platform powered by NLP, semantic similarity matching, and ATS simulation — built with FastAPI, React, and MongoDB.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?style=flat&logo=mongodb&logoColor=white)](https://mongodb.com)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Setup](#environment-setup)
  - [Running with Docker](#running-with-docker-recommended)
  - [Running Locally (Manual)](#running-locally-manual)
- [API Reference](#-api-reference)
- [NLP Engine](#-nlp-engine)
- [Role-Based Access Control](#-role-based-access-control)
- [Admin Dashboard](#-admin-dashboard)
- [Configuration](#-configuration)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🧠 Overview

**AI Resume Analyzer** is a production-ready application that allows job seekers to upload their resumes (PDF/DOCX) and receive an intelligent, data-driven evaluation based on a selected job profile and career level.

The system simulates real ATS (Applicant Tracking System) behavior, extracts skills using NLP, computes semantic similarity between the resume and job requirements, and provides a comprehensive score breakdown with actionable improvement suggestions.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **Resume Parsing** | Extract structured text from PDF and DOCX files |
| 🧬 **NLP Skill Extraction** | Identify 60+ technical and soft skills using spaCy + custom patterns |
| 🎯 **ATS Compatibility Check** | Simulate keyword-based ATS filtering with pass/fail results |
| 📊 **Semantic Similarity** | Match resume content to job descriptions using Sentence Transformers |
| 🏆 **Score Breakdown** | Multi-dimensional scoring: skills, formatting, keywords, semantics |
| 📈 **Selection Probability** | Predict hiring likelihood for the given job level |
| 💼 **7 Career Levels** | Fresher → Internship → Junior → Mid-Level → Senior → Team Lead → Manager |
| 🤖 **AI Feedback (Gemini)** | Context-aware improvement suggestions via Google Gemini API |
| 📝 **Resume Rewriter** | AI-assisted section rewriting for better impact |
| 📋 **Bulk Resume Ranking** | Upload and rank multiple resumes for a single job role |
| 🛡️ **Role-Based Auth** | JWT-secured endpoints with User and Admin roles |
| 📊 **Admin Analytics** | Charts, stats, user management, and resume logs dashboard |
| 🐳 **Docker Ready** | Single-command deployment with Docker Compose |

---

## 🛠 Tech Stack

### Backend
| Layer | Technology |
|---|---|
| Framework | FastAPI 0.104 |
| Runtime | Python 3.11+ |
| Database | MongoDB 7 (via Motor async driver) |
| Authentication | JWT (python-jose) + bcrypt |
| NLP | spaCy, NLTK, scikit-learn (TF-IDF) |
| Semantic ML | Sentence Transformers (`all-MiniLM-L6-v2`) |
| AI Integration | Google Gemini API |
| File Parsing | pdfplumber, python-docx |
| Email | SMTP (Gmail App Password) |
| Server | Uvicorn (ASGI) |

### Frontend
| Layer | Technology |
|---|---|
| Framework | React 18 + Vite 5 |
| Routing | React Router v6 |
| Styling | Tailwind CSS v3 |
| Charts | Recharts |
| Animations | Framer Motion |
| HTTP Client | Axios |
| Icons | Lucide React |

### Infrastructure
| Component | Technology |
|---|---|
| Containerisation | Docker + Docker Compose |
| Database Volume | MongoDB persistent volume |
| Reverse Proxy | (Nginx — optional, not included by default) |

---

## 📁 Project Structure

```
ai-resume-analyzer/
│
├── backend/                        # FastAPI application
│   ├── analytics/                  # Stats service & chart data generators
│   ├── config/                     # Database, logger, settings (Pydantic)
│   ├── job_profiles/               # JSON profiles for 7 career levels
│   │   ├── fresher.json
│   │   ├── junior.json
│   │   ├── mid_level.json
│   │   ├── senior.json
│   │   ├── team_lead.json
│   │   ├── manager.json
│   │   └── internship.json
│   ├── middleware/                 # Auth dependencies, rate limiter, error handler
│   ├── models/                     # MongoDB document models (User, Resume, Analysis)
│   ├── nlp/                        # Core NLP engine
│   │   ├── keyword_extractor.py    # spaCy-based skill extraction
│   │   ├── keyword_analyzer.py     # Keyword gap analysis
│   │   ├── semantic_matcher.py     # Sentence Transformer similarity
│   │   ├── section_analyzer.py     # Resume section detection
│   │   ├── ats_checker.py          # ATS keyword simulation
│   │   ├── resume_scorer.py        # Final score computation
│   │   ├── similarity.py           # TF-IDF cosine similarity
│   │   ├── tfidf_vectorizer.py     # Custom TF-IDF implementation
│   │   └── preprocessing.py        # Text cleaning & normalisation
│   ├── routes/                     # API route handlers
│   │   ├── auth_routes.py          # /api/auth/*
│   │   ├── resume_routes.py        # /api/resume/*
│   │   ├── analysis_routes.py      # /api/analysis/*
│   │   ├── ai_routes.py            # /api/ai/* (Gemini integration)
│   │   ├── admin_routes.py         # /api/admin/*
│   │   └── report_routes.py        # /api/report/*
│   ├── schemas/                    # Pydantic request/response schemas
│   ├── services/                   # Business logic layer
│   ├── utils/                      # Security helpers, validators
│   ├── main.py                     # FastAPI app entry point
│   ├── Dockerfile                  # Backend container definition
│   ├── requirements.txt            # Python dependencies
│   └── .env.example                # Environment variable template
│
├── frontend/                       # React + Vite application
│   ├── src/
│   │   ├── api/                    # Axios API client modules
│   │   ├── charts/                 # Recharts visualisation components
│   │   ├── components/             # Reusable UI components
│   │   │   ├── admin/              # Admin-specific components
│   │   │   ├── analysis/           # Resume analysis result panels
│   │   │   ├── auth/               # Login & Register forms
│   │   │   ├── common/             # Buttons, Modals, Loaders, etc.
│   │   │   ├── job/                # Job description input component
│   │   │   ├── layout/             # Navbar, Sidebar
│   │   │   └── upload/             # Resume upload dropzone
│   │   ├── context/                # React context (Auth, Theme)
│   │   ├── hooks/                  # Custom React hooks
│   │   ├── pages/                  # Route-level page components
│   │   │   ├── admin/              # Admin dashboard pages
│   │   │   └── user/               # User dashboard
│   │   ├── router/                 # Protected & Admin route guards
│   │   ├── styles/                 # Global CSS & Tailwind variables
│   │   └── utils/                  # Date formatter, error handler
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
├── docker-compose.yml              # Full-stack container orchestration
├── API_DOCUMENTATION.md            # Detailed API endpoint reference
└── README.md                       # ← You are here
```

---

## 🚀 Getting Started

### Prerequisites

Make sure you have the following installed:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ≥ 24 (recommended path)
- **Or**, for manual setup:
  - Python 3.11+
  - Node.js 18+
  - MongoDB 7 (local or Atlas)

---

### Environment Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/ai-resume-analyzer.git
   cd ai-resume-analyzer
   ```

2. **Create the backend `.env` file**

   ```bash
   cp backend/.env.example backend/.env
   ```

3. **Edit `backend/.env`** and fill in all required values:

   ```env
   # ── Database ──────────────────────────────────────────────
   MONGO_URI=mongodb://localhost:27017
   MONGO_DB=resume_analyzer

   # ── JWT Security ──────────────────────────────────────────
   # Generate a strong key: python -c "import secrets; print(secrets.token_hex(32))"
   SECRET_KEY=your-strong-random-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=1440

   # ── Google Gemini AI (optional — for AI feedback features) ─
   GEMINI_API_KEY=your-gemini-api-key-here

   # ── Email / SMTP (optional — for notifications) ───────────
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_EMAIL=your-email@gmail.com
   SMTP_APP_PASSWORD=your-gmail-app-password
   ```

   > ⚠️ **Security Note:** Never commit your `.env` file. It is already listed in `.gitignore`. Rotate any credentials that were previously exposed in version control.

---

### Running with Docker (Recommended)

The entire stack (MongoDB + Backend + Frontend) starts with a single command:

```bash
docker-compose up --build
```

| Service | URL |
|---|---|
| Frontend (React) | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (ReDoc) | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |

To stop and remove containers:

```bash
docker-compose down
```

To also remove the persistent MongoDB volume:

```bash
docker-compose down -v
```

---

### Running Locally (Manual)

#### 1. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Download Sentence Transformer model
python download_models.py

# Start the development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at **http://localhost:5173**.

---

## 📡 API Reference

The full API documentation is available interactively at `/docs` (Swagger UI) or `/redoc` when the backend is running.

### Base URL
```
http://localhost:8000/api
```

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/auth/register` | Register a new user | No |
| `POST` | `/auth/login` | Login and receive JWT token | No |
| `GET` | `/auth/me` | Get current user profile | Yes |

### Resume Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/resume/upload` | Upload a PDF or DOCX resume | Yes |
| `GET` | `/resume/list` | List all resumes for the current user | Yes |
| `DELETE` | `/resume/{id}` | Delete a specific resume | Yes |

### Analysis Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/analysis/analyze` | Run full NLP analysis on a resume | Yes |
| `GET` | `/analysis/history` | Get analysis history for current user | Yes |
| `GET` | `/analysis/{id}` | Get a specific analysis result | Yes |
| `POST` | `/analysis/bulk-rank` | Rank multiple resumes against a job profile | Yes |

### AI Endpoints (Gemini)

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `POST` | `/ai/feedback` | Generate AI feedback for an analysis | Yes |
| `POST` | `/ai/rewrite` | AI-rewrite a resume section | Yes |

### Admin Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/admin/stats` | Platform-wide statistics | Admin |
| `GET` | `/admin/users` | List all registered users | Admin |
| `GET` | `/admin/resume-logs` | View all resume analysis logs | Admin |
| `GET` | `/admin/analytics/charts` | Chart data for analytics dashboard | Admin |
| `DELETE` | `/admin/users/{id}` | Delete a user | Admin |

### Report Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/report/{analysis_id}` | Download PDF report for an analysis | Yes |

> **Authentication:** All protected endpoints require a `Bearer` token in the `Authorization` header:
> ```
> Authorization: Bearer <your_jwt_token>
> ```

---

## 🔬 NLP Engine

The analysis pipeline runs through the following stages in sequence:

```
Resume File (PDF/DOCX)
        │
        ▼
  Text Extraction  ──────── pdfplumber / python-docx
        │
        ▼
  Preprocessing  ────────── Tokenisation, stopword removal, lemmatisation
        │
        ▼
  Section Detection  ─────── Identify: Summary, Experience, Skills, Education
        │
        ▼
  Skill Extraction  ──────── spaCy NER + 60+ skill pattern matching
        │
        ▼
  Keyword Analysis  ──────── TF-IDF gap analysis against job profile
        │
        ▼
  Semantic Matching  ─────── Sentence Transformer cosine similarity
        │
        ▼
  ATS Simulation  ────────── Keyword density & formatting compliance
        │
        ▼
  Score Computation  ─────── Weighted multi-dimensional final score
        │
        ▼
  Analysis Result  ───────── JSON response with scores, gaps, suggestions
```

**Score Dimensions:**

| Dimension | Weight | Description |
|---|---|---|
| Skill Match | 35% | How many required skills are present |
| Semantic Similarity | 25% | Contextual relevance to job description |
| Keyword Coverage | 20% | ATS keyword density score |
| Formatting Quality | 10% | Section completeness & structure |
| Experience Alignment | 10% | Career level match |

---

## 🔐 Role-Based Access Control

The system supports two roles managed via JWT claims:

| Role | Access |
|---|---|
| **User** | Upload resumes, run analyses, view own history, access AI feedback |
| **Admin** | All User permissions + platform stats, all users/logs, admin dashboard |

**Admin Account:** The admin role is assigned by email. Set the admin email in `backend/routes/auth_routes.py` (`ADMIN_EMAIL` constant) or via a database migration script.

**JWT Flow:**
```
POST /api/auth/login
  └── Returns: { access_token, token_type }
  
All protected requests:
  └── Header: Authorization: Bearer <access_token>
```

---

## 📊 Admin Dashboard

Accessible at `/admin` (requires Admin role), the dashboard includes:

- **Overview Stats** — Total users, resumes analysed, average scores, active sessions
- **Analytics Page** — Time-series charts for uploads, match score distributions, skill gap analysis
- **Users Table** — Manage all registered users, view activity, revoke access
- **Resume Logs** — Full audit log of every analysis run on the platform
- **Features Overview** — System capability summary

---

## ⚙️ Configuration

All backend configuration is managed through environment variables loaded via `pydantic-settings`. Refer to `backend/.env.example` for the full list of supported variables.

| Variable | Default | Description |
|---|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGO_DB` | `resume_analyzer` | Database name |
| `SECRET_KEY` | *(required)* | JWT signing secret — must be changed |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime (24 hours) |
| `GEMINI_API_KEY` | `None` | Google Gemini API key (optional) |
| `SMTP_EMAIL` | `""` | Gmail address for notifications |
| `SMTP_APP_PASSWORD` | `""` | Gmail App Password |
| `MAX_FILE_SIZE` | `26214400` | Max upload size in bytes (25 MB) |
| `DEBUG` | `false` | Enable debug mode |
| `RATE_LIMIT_REQUESTS_PER_MINUTE` | `100` | API rate limit per IP |

---

## 🤝 Contributing

Contributions are welcome. Please follow this workflow:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes and write tests where applicable
4. Ensure the backend starts cleanly: `uvicorn main:app --reload`
5. Commit with a descriptive message: `git commit -m "feat: add bulk export endpoint"`
6. Push to your fork: `git push origin feature/your-feature-name`
7. Open a Pull Request against `main`

**Code Style:**
- Backend: follow [PEP 8](https://peps.python.org/pep-0008/), use type hints throughout
- Frontend: follow Airbnb React style guide, use functional components with hooks

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

Built with ❤️ by [Aditya Tiwari]
(https://github.com/Aditya-9753)

<div align="center">

Built with ❤️ using FastAPI, React, and the power of NLP

</div>
