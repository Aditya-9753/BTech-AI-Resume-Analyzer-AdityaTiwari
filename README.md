# AI Resume Analyzer

Full-stack AI-powered resume evaluation platform with intelligent NLP analysis, ATS scoring, and job-level matching.

## 🚀 Features

- **AI-Powered Analysis**: Advanced NLP using Sentence Transformers (BERT)
- **Multiple Analysis Modes**:
  - Normal Mode: General resume evaluation
  - Job-Level Mode: Role-specific analysis (Internship, Fresher, Junior, Mid-Level, Senior, Team Lead, Manager)
- **Intelligent Scoring**:
  - Skills Match (40%)
  - Experience Match (30%)
  - Education Match (30%)
  - Adaptive weights based on job level
- **ATS Compatibility Checker**: Detects formatting issues for ATS systems
- **Selection Probability**: Predicts likelihood of resume shortlisting
- **Detailed Insights**:
  - Missing skills analysis
  - Actionable improvement suggestions
  - Interactive charts and visualizations
- **Resume History**: Track all past analyses
- **Admin Dashboard**: User stats, resume logs, aggregate analytics

## 🏗️ Project Structure

```
ai-resume-analyzer/
├── backend/                          # FastAPI backend
│   ├── main.py                      # App entry point
│   ├── requirements.txt             # Python dependencies
│   ├── .env                         # Environment variables
│   │
│   ├── config/
│   │   ├── settings.py             # App settings
│   │   └── database.py             # MongoDB connection
│   │
│   ├── models/                      # Pydantic models
│   │   ├── user_model.py
│   │   ├── resume_model.py
│   │   └── analysis_model.py
│   │
│   ├── schemas/                     # Request/response schemas
│   │   ├── user_schema.py
│   │   ├── resume_schema.py
│   │   └── analysis_schema.py
│   │
│   ├── routes/                      # API endpoints
│   │   ├── auth_routes.py
│   │   ├── analysis_routes.py
│   │   └── admin_routes.py
│   │
│   ├── services/                    # Business logic
│   │   ├── auth_service.py
│   │   ├── analysis_service.py
│   │   └── job_level_service.py
│   │
│   ├── nlp/                         # NLP processors
│   │   ├── preprocessing.py
│   │   ├── skill_extractor.py
│   │   ├── semantic_matcher.py
│   │   ├── ats_checker.py
│   │   └── resume_scorer.py
│   │
│   ├── utils/
│   │   ├── security.py              # JWT, password hashing
│   │   └── file_parser.py           # PDF/DOCX extraction
│   │
│   ├── job_profiles/                # Job level definitions
│   │   ├── internship.json
│   │   ├── fresher.json
│   │   ├── junior.json
│   │   ├── mid_level.json
│   │   ├── senior.json
│   │   ├── team_lead.json
│   │   └── manager.json
│   │
│   └── tests/                       # Unit tests
│
├── frontend/                        # React (Vite) frontend
│   ├── public/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   │
│   │   ├── router/
│   │   │   ├── routes.jsx           # All routes
│   │   │   └── ProtectedRoute.jsx
│   │   │
│   │   ├── api/
│   │   │   ├── authApi.js
│   │   │   ├── analysisApi.js
│   │   │   └── adminApi.js
│   │   │
│   │   ├── pages/
│   │   │   ├── HomePage.jsx
│   │   │   ├── LoginPage.jsx
│   │   │   ├── RegisterPage.jsx
│   │   │   ├── ResumeUploadPage.jsx
│   │   │   ├── ResultPage.jsx
│   │   │   ├── HistoryPage.jsx
│   │   │   └── admin/
│   │   │       └── AdminDashboard.jsx
│   │   │
│   │   └── styles/
│   │       └── globals.css
│   │
│   ├── package.json
│   ├── vite.config.js
│   └── .env
│
├── docker-compose.yml                # Local dev setup
├── .gitignore
└── README.md
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **MongoDB** (Motor async) - NoSQL database
- **Sentence Transformers** - BERT-based semantic similarity
- **scikit-learn** - TF-IDF vectorization
- **pdfplumber** / **python-docx** - File parsing
- **JWT** & **Passlib** - Authentication & security

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **React Router** - Navigation
- **Axios** - HTTP client

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB 7+ (or Docker)
- Docker & Docker Compose (optional)

## ⚡ Quick Start (Docker)

```bash
# Clone the repo
git clone <repo-url>
cd ai-resume-analyzer

# Start all services
docker-compose up

# Access:
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# MongoDB: localhost:27017
```

## 🚀 Manual Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up MongoDB (ensure it's running on localhost:27017)

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Access at http://localhost:5173
```

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Analysis
- `POST /api/analysis/run` - Analyze resume (form-data: file, mode, job_level)
- `GET /api/analysis/history` - Get user's analysis history

### Admin
- `GET /api/admin/stats` - Get dashboard statistics

## 🔍 Analysis Workflow

1. **User registers/logs in**
2. **Upload resume** (PDF/DOCX)
3. **Select analysis mode**:
   - Normal: General evaluation
   - Job-Level: Select from 7 job levels
4. **System processes**:
   - Extracts text from resume
   - Cleans & preprocesses text
   - Extracts skills using regex matching
   - Computes semantic similarity (BERT)
   - Checks ATS compatibility
   - Calculates composite score
   - Generates suggestions
   - Predicts selection probability
5. **View detailed results** with graphs and insights
6. **Track history** of all analyses

## 🎯 Job Levels

- **Internship**: 0.5 yrs exp, basic skills
- **Fresher**: 1 yr exp, foundation skills
- **Junior**: 2 yrs exp, practical skills
- **Mid-Level**: 4 yrs exp, balanced profile
- **Senior**: 7 yrs exp, leadership expected
- **Team Lead**: 8 yrs exp, management skills
- **Manager/Architect**: 10 yrs exp, strategic skills

## 📊 Scoring System

**Match Score** = (Skills × weight) + (Experience × weight) + (Education × weight)

Weights vary by job level. See [backend/nlp/resume_scorer.py](backend/nlp/resume_scorer.py).

**Selection Probability** = (Match Score × 0.65) + (ATS Score × 0.20) + (Semantic Score × 0.15)

## 🔒 Security

- Password hashing with bcrypt
- JWT-based authentication
- Protected routes
- CORS configured
- Environment variables for secrets

## 📝 Configuration

### Backend (.env)
```
MONGO_URI=mongodb://localhost:27017
MONGO_DB=resume_analyzer
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000/api
```

## 🧪 Testing

```bash
cd backend
pytest tests/
```

## 🚢 Deployment

- **Backend**: Deploy to AWS Lambda, Heroku, DigitalOcean, or GCP Cloud Run
- **Frontend**: Deploy to Vercel, Netlify, or AWS S3 + CloudFront
- **Database**: Use MongoDB Atlas (cloud) or manage your own instance

## 📈 Future Enhancements

- [ ] Resume template suggestions
- [ ] Real job posting comparison
- [ ] Email reports with PDF export
- [ ] Interview prep recommendations
- [ ] Skill certification recommendations
- [ ] Real-time collaboration features
- [ ] Mobile app version
- [ ] Custom NLP model training

## 📄 License

MIT

## 👨‍💻 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📧 Support

For issues, feature requests, or questions, please open a GitHub issue.

---

**Built with ❤️ using FastAPI, React, and AI**

