# API Documentation

Complete API Reference for AI Resume Analyzer Backend

## Base URL

```
http://localhost:8000
```

## Authentication

### JWT Tokens

All protected endpoints require a Bearer token in the Authorization header:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Token obtained from `/api/auth/login` endpoint. Valid for 24 hours by default.

---

## Authentication Endpoints

### User Registration

**Endpoint**: `POST /api/auth/register`

**Description**: Register a new user account

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "full_name": "John Doe"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Responses**:
- `400`: Email already registered or invalid password
- `422`: Validation error

---

### User Login

**Endpoint**: `POST /api/auth/login`

**Description**: Authenticate user and get JWT token

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Responses**:
- `401`: Invalid email or password
- `422`: Validation error

---

### Get Current User

**Endpoint**: `GET /api/auth/me`

**Description**: Get authenticated user's profile

**Headers**:
```
Authorization: Bearer {token}
```

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_admin": false
}
```

**Error Responses**:
- `401`: Invalid or missing token
- `404`: User not found

---

## Resume Analysis Endpoints

### Run Resume Analysis

**Endpoint**: `POST /api/analysis/run`

**Description**: Upload and analyze a resume

**Headers**:
```
Authorization: Bearer {token}
Content-Type: multipart/form-data
```

**Request Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | File | Yes | Resume file (PDF or DOCX, max 25 MB) |
| `mode` | String | Yes | `normal` or `job-level` |
| `job_level` | String | When mode=job-level | Job level (see values below) |

**Job Level Values**:
- `Internship`
- `Fresher`
- `Junior`
- `Mid-Level`
- `Senior`
- `Team Lead`
- `Manager`

**Example cURL**:
```bash
curl -X POST "http://localhost:8000/api/analysis/run" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "mode=job-level" \
  -F "job_level=Mid-Level" \
  -F "file=@resume.pdf"
```

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "mode": "job-level",
    "job_level": "Mid-Level",
    "match_score": 75.3,
    "score_breakdown": {
      "skills": 82.0,
      "experience": 70.5,
      "education": 72.0
    },
    "graph_data": {
      "score_chart": [
        {"label": "Skills", "value": 82.0},
        {"label": "Experience", "value": 70.5},
        {"label": "Education", "value": 72.0}
      ],
      "skill_comparison": [
        {"label": "Found", "value": 15},
        {"label": "Missing", "value": 8}
      ]
    },
    "missing_skills": ["Kubernetes", "GraphQL", "Microservices"],
    "ats_score": 85.0,
    "semantic_score": 78.5,
    "selection_probability": 72.4,
    "suggestions": [
      "Add missing skills: Kubernetes, GraphQL, Microservices",
      "Gain 1.5 more years of experience or highlight soft skills",
      "Use industry keywords and align resume language with job requirements"
    ],
    "extracted_skills": ["Python", "Java", "SQL", "REST API", "Docker", ...]
  },
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

**Score Breakdown**:
- **match_score**: Overall match percentage (0-100)
- **skills_score**: Skill matching percentage (0-100)
- **experience_score**: Experience relevance (0-100)
- **education_score**: Educational qualification match (0-100)
- **ats_score**: ATS compatibility (0-100)
- **semantic_score**: Job requirement alignment (0-100)
- **selection_probability**: Likelihood of job selection (0-100)

**Error Responses**:
- `400`: Invalid mode or missing job_level
- `413`: File too large (>25 MB)
- `422`: Validation error

---

### Get Analysis History

**Endpoint**: `GET /api/analysis/history?limit=50&skip=0`

**Description**: Get user's previous resume analyses

**Headers**:
```
Authorization: Bearer {token}
```

**Query Parameters**:
| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `limit` | Integer | 50 | 200 | Number of records to return |
| `skip` | Integer | 0 | - | Pagination offset |

**Response** (200 OK):
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "filename": "john_doe_resume.pdf",
    "mode": "job-level",
    "job_level": "Senior",
    "match_score": 82.5,
    "ats_score": 88.0,
    "created_at": "2024-01-15T10:30:45.123456"
  },
  {
    "id": "507f1f77bcf86cd799439012",
    "filename": "resume_v2.docx",
    "mode": "normal",
    "job_level": null,
    "match_score": 75.0,
    "ats_score": 82.0,
    "created_at": "2024-01-14T09:15:20.654321"
  }
]
```

**Error Responses**:
- `401`: Invalid or missing token
- `500`: Server error

---

### Get Analysis Details

**Endpoint**: `GET /api/analysis/detail/{analysis_id}`

**Description**: Get detailed results for a specific analysis

**Headers**:
```
Authorization: Bearer {token}
```

**URL Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| `analysis_id` | String | MongoDB ObjectId of analysis |

**Response** (200 OK):
```json
{
  "id": "507f1f77bcf86cd799439011",
  "filename": "resume.pdf",
  "mode": "job-level",
  "job_level": "Mid-Level",
  "analysis": {
    "match_score": 75.3,
    "score_breakdown": {...},
    "graph_data": {...},
    "missing_skills": [...],
    "ats_score": 85.0,
    "semantic_score": 78.5,
    "selection_probability": 72.4,
    "suggestions": [...]
  },
  "created_at": "2024-01-15T10:30:45.123456"
}
```

**Error Responses**:
- `400`: Invalid analysis ID format
- `404`: Analysis not found
- `401`: Invalid or missing token

---

## Admin Endpoints

All admin endpoints require user with `is_admin=true`.

### Get Dashboard Statistics

**Endpoint**: `GET /api/admin/stats`

**Description**: Get overall platform statistics

**Response** (200 OK):
```json
{
  "total_users": 150,
  "total_resumes": 342,
  "total_analyses": 342,
  "recent_analyses_7d": 45
}
```

---

### Get Skill Gaps

**Endpoint**: `GET /api/admin/skill-gaps?top_n=10`

**Description**: Get top missing skills across all resumes

**Query Parameters**:
| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `top_n` | Integer | 10 | 50 | Number of top skills to return |

**Response** (200 OK):
```json
{
  "top_n": 10,
  "count": 8,
  "data": [
    {"skill": "Kubernetes", "count": 45},
    {"skill": "GraphQL", "count": 38},
    {"skill": "Microservices", "count": 32},
    {"skill": "AWS Lambda", "count": 28},
    {"skill": "TensorFlow", "count": 25},
    {"skill": "React Native", "count": 22},
    {"skill": "Apache Kafka", "count": 20},
    {"skill": "Elasticsearch", "count": 18}
  ]
}
```

---

### Get Score Distribution

**Endpoint**: `GET /api/admin/score-distribution`

**Description**: Get distribution of match scores

**Response** (200 OK):
```json
{
  "total": 342,
  "data": [
    {"range": "0-20", "count": 12},
    {"range": "20-40", "count": 28},
    {"range": "40-60", "count": 85},
    {"range": "60-80", "count": 145},
    {"range": "80-100", "count": 72}
  ]
}
```

---

### Get Resume Upload Trends

**Endpoint**: `GET /api/admin/uploads-chart?days=30`

**Description**: Get resume upload trends over time

**Query Parameters**:
| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `days` | Integer | 30 | 365 | Number of days to include |

**Response** (200 OK):
```json
{
  "days": 30,
  "data": [
    {"date": "2024-01-01", "uploads": 5},
    {"date": "2024-01-02", "uploads": 8},
    {"date": "2024-01-03", "uploads": 12},
    ...
  ]
}
```

---

### Get Match Score Distribution

**Endpoint**: `GET /api/admin/match-score-distribution`

**Description**: Get match score distribution for visualization

**Response** (200 OK):
```json
{
  "total": 342,
  "data": [
    {"range": "0-20", "count": 8, "label": "Poor"},
    {"range": "20-40", "count": 25, "label": "Below Average"},
    {"range": "40-60", "count": 82, "label": "Average"},
    {"range": "60-80", "count": 142, "label": "Good"},
    {"range": "80-100", "count": 85, "label": "Excellent"}
  ]
}
```

---

### Get Recent Analyses

**Endpoint**: `GET /api/admin/recent-analyses?limit=20`

**Description**: Get most recent analyses from all users

**Query Parameters**:
| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `limit` | Integer | 20 | 100 | Number of records |

**Response** (200 OK):
```json
{
  "limit": 20,
  "count": 20,
  "data": [
    {
      "id": "507f1f77bcf86cd799439011",
      "filename": "resume.pdf",
      "user_id": "507f1f77bcf86cd799439001",
      "mode": "job-level",
      "job_level": "Senior",
      "match_score": 82.5,
      "created_at": "2024-01-15T10:30:45.123456"
    },
    ...
  ]
}
```

---

## Resume Management Endpoints

### List Resumes

**Endpoint**: `GET /api/resume/list`

**Description**: Get list of user's uploaded resumes

**Response** (200 OK):
```json
[
  {
    "id": "507f1f77bcf86cd799439011",
    "filename": "resume.pdf",
    "uploaded_at": "2024-01-15T10:30:45.123456"
  }
]
```

---

## Information Endpoints

### Get API Root

**Endpoint**: `GET /`

**Description**: Get API information and metadata

**Response** (200 OK):
```json
{
  "name": "AI Resume Analyzer",
  "version": "1.0.0",
  "status": "running",
  "documentation": "/docs",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

---

### Health Check

**Endpoint**: `GET /health`

**Description**: Check service health status

**Response** (200 OK):
```json
{
  "status": "healthy",
  "service": "AI Resume Analyzer API",
  "version": "1.0.0",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

**Status Values**:
- `healthy`: All systems operational
- `degraded`: Service running but database disconnected
- `unhealthy`: Service not operational

---

### Get Detailed API Info

**Endpoint**: `GET /info`

**Description**: Get comprehensive API information

**Response** (200 OK):
```json
{
  "name": "AI Resume Analyzer",
  "version": "1.0.0",
  "description": "Intelligent resume evaluation using advanced NLP and ATS simulation",
  "features": [
    "Resume upload and parsing (PDF/DOCX)",
    "Intelligent skill extraction (60+ tech skills)",
    "ATS compatibility checking",
    "Job-level specific analysis (7 career levels)",
    "Semantic similarity matching",
    "Selection probability prediction",
    "Admin dashboard with analytics"
  ],
  "endpoints": {
    "auth": "/api/auth/*",
    "resume": "/api/resume/*",
    "analysis": "/api/analysis/*",
    "admin": "/api/admin/*"
  },
  "documentation": {
    "swagger": "/docs",
    "redoc": "/redoc",
    "openapi": "/openapi.json"
  },
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

---

## Error Responses

### Standard Error Format

```json
{
  "detail": "Error description"
}
```

### Common HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 201 | Created | Resource created |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily unavailable |

---

## Rate Limiting

- **Limit**: 100 requests per minute per IP
- **Headers** (when available):
  - `X-RateLimit-Limit`: Request limit
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Reset time (Unix timestamp)

---

## Examples

### Complete Workflow: Registration → Analysis

```bash
# 1. Register
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
# Response: {"access_token": "...", "token_type": "bearer"}

# 2. Save token
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# 3. Upload and analyze resume
curl -X POST "http://localhost:8000/api/analysis/run" \
  -H "Authorization: Bearer $TOKEN" \
  -F "mode=job-level" \
  -F "job_level=Senior" \
  -F "file=@resume.pdf"

# 4. Get analysis history
curl -X GET "http://localhost:8000/api/analysis/history?limit=10" \
  -H "Authorization: Bearer $TOKEN"

# 5. Get specific analysis details
curl -X GET "http://localhost:8000/api/analysis/detail/507f1f77bcf86cd799439011" \
  -H "Authorization: Bearer $TOKEN"
```

### Python Client Example

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Register
response = requests.post(f"{BASE_URL}/api/auth/register", json={
    "email": "user@example.com",
    "password": "SecurePass123!",
    "full_name": "John Doe"
})
token = response.json()["access_token"]

# Upload resume
files = {"file": open("resume.pdf", "rb")}
data = {"mode": "job-level", "job_level": "Senior"}
headers = {"Authorization": f"Bearer {token}"}

response = requests.post(
    f"{BASE_URL}/api/analysis/run",
    files=files,
    data=data,
    headers=headers
)
result = response.json()
print(f"Match Score: {result['data']['match_score']}")
```

---

**Last Updated**: January 2024  
**API Version**: 1.0.0  
**Status**: Production Ready ✓
