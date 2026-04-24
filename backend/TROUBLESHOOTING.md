# Backend Troubleshooting Guide

Common issues and solutions for the AI Resume Analyzer Backend

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Database Connection](#database-connection)
3. [Authentication Problems](#authentication-problems)
4. [File Upload Issues](#file-upload-issues)
5. [Analysis Pipeline Issues](#analysis-pipeline-issues)
6. [Performance Problems](#performance-problems)
7. [Deployment Issues](#deployment-issues)

---

## Installation Issues

### Python Version Mismatch

**Error**: `Python 3.9+ required`

**Causes**:
- Python too old (< 3.9)
- Wrong Python executable in PATH

**Solutions**:
```bash
# Check Python version
python --version
python3 --version

# Install Python 3.9+ from python.org or:
# macOS: brew install python@3.11
# Windows: Download from python.org
# Linux: sudo apt-get install python3.11
```

---

### Virtual Environment Issues

**Error**: `No module named 'fastapi'` or `ModuleNotFoundError`

**Causes**:
- Virtual environment not activated
- Dependencies not installed

**Solutions**:
```bash
# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Verify correct Python is used
which python  # macOS/Linux
where python  # Windows

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

### Dependency Installation Timeout

**Error**: `ERROR: HTTP 2.0 Connection Timeout`

**Causes**:
- Slow internet connection
- PyPI server issues
- Large package downloads (transformers, torch)

**Solutions**:
```bash
# Increase timeout
pip install --default-timeout=1000 -r requirements.txt

# Use alternative PyPI mirror
pip install -i https://pypi.aliyun.com/simple -r requirements.txt

# Install packages gradually
pip install fastapi uvicorn motor
pip install sentence-transformers
pip install torch  # This one takes time
```

---

### Out of Memory During Installation

**Error**: `Killed` or `MemoryError` when installing `torch` or `sentence-transformers`

**Causes**:
- Limited RAM (typical: need 2GB+ for torch)
- Many background processes using RAM

**Solutions**:
```bash
# Close other applications and try again
pip install torch

# On low-memory systems, use smaller models
# Edit main.py: change model to 'distiluse-base-multilingual-cased-v2'

# Or install CPU-only torch (smaller)
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

---

## Database Connection

### MongoDB Connection Refused

**Error**: `ServerSelectionTimeoutError` or `Connection refused`

**Causes**:
- MongoDB not running
- Wrong connection string
- Port 27017 in use

**Solutions**:
```bash
# Check if MongoDB is running
# Windows: Services → MongoDB
# macOS: brew services list
# Linux: sudo systemctl status mongod

# Start MongoDB
# Windows: net start MongoDB
# macOS: brew services start mongodb-community
# Linux: sudo systemctl start mongod
# Docker: docker run -d -p 27017:27017 mongo

# Test connection
mongosh  # MongoDB shell

# Check .env file
cat .env
# Verify MONGO_URI is correct
```

---

### MongoDB Authentication Failed

**Error**: `Authentication failed` or `authentication error`

**Causes**:
- Wrong username/password for Atlas
- User doesn't have database access
- Connection string format incorrect

**Solutions**:
```
# Atlas connection string format:
mongodb+srv://username:password@clustername.mongodb.net/databasename

# Common mistakes:
- Missing @ before cluster
- @ in password not URL-encoded
- User doesn't exist in project

# Solution:
1. Go to MongoDB Atlas → Database Access
2. Verify user exists and password is correct
3. URL-encode password if needed (@=%40, etc.)
4. Use correct cluster name
```

---

### Database Timeout

**Error**: `WaitQueueTimeoutError` or `Connection timeout`

**Causes**:
- Database overloaded
- Network connection issues
- Slow network

**Solutions**:
```bash
# Increase timeout in config/settings.py
# Change timeout from default 30s to 60s
MONGO_TIMEOUT=60000

# Check network connectivity
ping google.com
ping your-mongodb-host

# For Atlas, add IP to whitelist
# MongoDB Atlas → Network Access → Add IP Address
```

---

## Authentication Problems

### JWT Token Invalid

**Error**: `Invalid auth token` or `401 Unauthorized`

**Causes**:
- Token expired (24-hour default)
- Wrong SECRET_KEY changed between restarts
- Malformed token
- Token not sent in header

**Solutions**:
```bash
# Re-login to get fresh token
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}'

# Correct Authorization header format:
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

# Not valid:
Authorization: eyJhbGciOiJIUzI1NiIs...  # Missing "Bearer"
Authorization: "Bearer eyJhbGc..."        # Quotes invalid
```

---

### Cannot Login (User Not Found)

**Error**: `Invalid email or password`

**Causes**:
- User doesn't exist
- Wrong password
- Email address different (case-sensitive in some systems)

**Solutions**:
```bash
# Register new user
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email":"user@example.com",
    "password":"SecurePass123!",
    "full_name":"User Name"
  }'

# Check MongoDB for existing users
mongosh
> db.users.find({})
```

---

### Password Hashing Issues

**Error**: `Signup works but login fails`

**Causes**:
- Passlib not installed correctly
- Bcrypt backend not working

**Solutions**:
```bash
pip install --force-reinstall passlib bcrypt

# Test hashing
python -c "from passlib.context import CryptContext; pwd_context = CryptContext(schemes=['bcrypt']); print(pwd_context.hash('test'))"
```

---

## File Upload Issues

### File Size Too Large

**Error**: `File size exceeds 25 MB limit` (HTTP 413)

**Causes**:
- Resume file is too large
- Limit set to 25 MB in code

**Solutions**:
```bash
# Option 1: Compress PDF
# Use PDF compression tool or:
gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook \
   -dNOPAUSE -dQUIET -dBATCH -sOutputFile=compressed.pdf input.pdf

# Option 2: Increase limit in analysis_routes.py
# Change: if len(contents) > 25 * 1024 * 1024:
# To:     if len(contents) > 50 * 1024 * 1024:
```

---

### Unsupported File Type

**Error**: `Unsupported file type` (HTTP 400)

**Causes**:
- File is not PDF or DOCX
- File extension incorrect
- .doc (old Word) not supported

**Solutions**:
```bash
# Convert to supported format:
# - PDF: Use any PDF generator
# - DOCX: Open in Word/LibreOffice and Save As .docx

# Check supported types in file_parser.py:
# - .pdf
# - .docx
# - .doc (may not work properly)
```

---

### PDF Text Extraction Empty

**Error**: Resume analyzed but no skills/content detected

**Causes**:
- PDF is image-only (scanned document)
- Text is not selectable
- PDF is corrupted

**Solutions**:
```bash
# Test PDF extraction locally
python -c "
import pdfplumber
with pdfplumber.open('resume.pdf') as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        print(f'Page {i}: {len(text)} chars extracted')
        if text:
            print(text[:200])
"

# If empty, convert with OCR:
# Use: tesseract, pytesseract, or online OCR tools
pip install pytesseract
```

---

### DOCX Extraction Failing

**Error**: `Error processing DOCX` or corrupted message

**Causes**:
- DOCX file is corrupted
- Not actually a DOCX (might be renamed file)
- Missing dependencies

**Solutions**:
```bash
# Verify DOCX is valid
python -c "
import docx
doc = docx.Document('resume.docx')
print(f'Paragraphs: {len(doc.paragraphs)}')
for para in doc.paragraphs[:5]:
    print(para.text)
"

# Reinstall dependency
pip install --force-reinstall python-docx

# Try opening and re-saving in Word/LibreOffice
```

---

## Analysis Pipeline Issues

### No Skills Detected

**Error**: Analysis completes but `extracted_skills` is empty

**Causes**:
- Resume text very short
- Skills not in COMMON_SKILLS library
- Text extraction failed

**Solutions**:
```bash
# Check extracted text
python -c "
from backend.nlp.preprocessing import clean_text
from backend.nlp.skill_extractor import extract_skills

text = 'Your resume text here'
cleaned = clean_text(text)
skills, library = extract_skills(cleaned)
print(f'Found: {skills}')
print(f'Library has {len(library)} skills')
"

# Add missing skills to nlp/skill_extractor.py:
COMMON_SKILLS.append('your_skill')
```

---

### Poor Match Score

**Error**: Match score is very low (< 30) when it shouldn't be

**Causes**:
- Key skills not in library
- Resume doesn't match job requirements
- Job level has strict requirements

**Solutions**:
```bash
# Switch to 'normal' mode instead of 'job-level'
# Normal mode is more lenient

# Check what's being detected:
# Examine returned 'missing_skills' list

# For job-level, consider lower career level:
# Senior → Mid-Level → Junior
```

---

### ATS Score Very Low

**Error**: ATS score is 20-30 when document is well-formatted

**Causes**:
- Document has tables (resume has table layout)
- Images or charts present
- Complex formatting detected

**Solutions**:
```bash
# Simplify resume formatting:
# - Remove tables (use text layout instead)
# - Remove images/charts
# - Use simple paragraph text
# - Stick to standard fonts

# Check what ATS is detecting:
python -c "
from backend.nlp.ats_checker import compute_ats_score

text = 'Your resume text'
score = compute_ats_score(text)
print(f'ATS Score: {score}')
# Check source code for what counts as issues
"
```

---

### Semantic Score Mismatch

**Error**: Semantic similarity seems wrong

**Causes**:
- Job profile text not relevant
- Resume uses different terminology
- Model limitations

**Solutions**:
```bash
# Test semantic matching directly
python -c "
from backend.nlp.semantic_matcher import similarity_score

resume = 'Experienced Python developer...'
job = 'Looking for Python expert...'
score = similarity_score(resume, job)
print(f'Similarity: {score}')
"

# Ensure job descriptions are in job_profiles/*.json
```

---

## Performance Problems

### Slow First Request (Model Download)

**Issue**: First request takes 30+ seconds

**Causes**:
- Sentence Transformers model downloading (~100 MB)
- Model caching to disk
- Normal behavior on first run

**Solutions**:
```bash
# Pre-download model before starting server
python -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
print('Model cached successfully')
"

# Subsequent requests will be fast (cached)
```

---

### High Memory Usage

**Error**: Process uses 1+ GB RAM

**Causes**:
- Sentence Transformers model in memory (~500 MB)
- Large PDF processing
- Database connections

**Solutions**:
```bash
# This is normal behavior
# Reduce by using smaller model:
# Change in semantic_matcher.py and resume_scorer.py:
# Model: 'multi-qa-distilbert-cos-v1'  # Smaller

# Or use CPU-only mode
export CUDA_VISIBLE_DEVICES=""
uvicorn main:app --reload
```

---

### Slow Analysis (Timeout)

**Error**: Analysis takes > 30 seconds or returns 504

**Causes**:
- Large PDF with many pages
- Slow semantic matching
- Overloaded system

**Solutions**:
```bash
# Check which step is slow by adding logging
# Increase timeout in reverse proxy/load balancer

# Optimize:
# - Use gzip compression
# - Cache model embeddings
# - Consider async task queue for heavy operations
```

---

## Deployment Issues

### Environment Variable Not Loaded

**Error**: `KeyError: MONGO_URI` when starting

**Causes**:
- .env file not found
- .env not in correct directory
- python-dotenv not working

**Solutions**:
```bash
# Ensure .env exists in backend/ directory
ls -la backend/.env

# Check contents
cat backend/.env

# Load manually if needed
export MONGO_URI=mongodb://localhost:27017
export SECRET_KEY=your_key
python -m uvicorn main:app --reload
```

---

### Docker Issues

**Error**: Container exits or can't connect to database

**Causes**:
- Environment variables not passed
- MongoDB not accessible from container
- Port mapping incorrect

**Solutions**:
```bash
# Proper Docker run:
docker run -d \
  -p 8000:8000 \
  -e MONGO_URI=mongodb://mongo:27017 \
  -e SECRET_KEY=your_secret_key \
  --network=resume_analyzer \
  resume-analyzer-backend

# For MongoDB in separate container:
docker network create resume_analyzer
docker run -d --name mongo --network resume_analyzer mongo:latest
docker run -d --name backend --network resume_analyzer \
  -p 8000:8000 \
  -e MONGO_URI=mongodb://mongo:27017 \
  resume-analyzer-backend
```

---

### Logging Not Working

**Error**: No logs in `logs/app.log`

**Causes**:
- logs/ directory doesn't exist
- Permission denied
- Logger not configured

**Solutions**:
```bash
# Create logs directory
mkdir -p backend/logs

# Grant permissions
chmod 755 backend/logs

# Verify logger setup in config/logger.py

# Check stderr/stdout
uvicorn main:app --reload  # Logs appear in console too
```

---

## Getting Help

### Enable Debug Logging

```bash
# Set log level to DEBUG
# Edit config/settings.py:
LOG_LEVEL = "DEBUG"

# Or via environment
export LOG_LEVEL=DEBUG
uvicorn main:app --reload

# Check logs/app.log for detailed information
tail -f backend/logs/app.log
```

### Common Log Messages

| Message | Meaning | Action |
|---------|---------|--------|
| `MongoDB connection successful` | DB working | None needed |
| `Job profile not found` | Invalid job_level | Use valid level |
| `Error extracting text from PDF` | File issue | Try different file |
| `Validation error` | Bad request format | Check API req |
| `Rate limited` | Too many requests | Wait a moment |

### Getting Stack Trace

```bash
# Run with full traceback
uvicorn main:app --reload --log-level debug > debug.log 2>&1

# View error details
tail -100 debug.log
```

### Report Issues

When reporting issues, include:
1. Error message and stack trace
2. Steps to reproduce
3. Environment: OS, Python version, MongoDB version
4. Content of `.env` (without secrets)
5. Relevant log lines from `logs/app.log`

---

**Last Updated**: January 2024  
**Backend Version**: 1.0.0
