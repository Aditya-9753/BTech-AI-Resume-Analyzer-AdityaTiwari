"""
Integration Tests for Backend

Run with: pytest tests/test_integration.py -v

These tests verify the complete resume analysis pipeline end-to-end.
Requires a running MongoDB instance and proper .env configuration.
"""

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from backend.main import app
from backend.config.database import db
import json
from pathlib import Path
from backend.config.database import db_manager


# ============================================================================
# SETUP
# ============================================================================

@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    """Initialize database for integration tests."""
    try:
        await db_manager.connect()
        # Set global reference
        from backend.config import database
        database.db = db_manager.db
        database.client = db_manager.client
        yield
        # Cleanup after all tests
        await db_manager.disconnect()
    except Exception as e:
        pytest.skip(f"Database not available for integration tests: {e}")


# ============================================================================
# FIXTURES
# ============================================================================

@pytest_asyncio.fixture
async def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest_asyncio.fixture
async def test_user_data():
    """Test user credentials."""
    return {
        "email": "testuser@example.com",
        "password": "TestPassword123!",
        "full_name": "Test User"
    }


@pytest_asyncio.fixture
async def test_token(client, test_user_data):
    """Get authentication token for test user."""
    # Clean up any existing test user
    await db.users.delete_one({"email": test_user_data["email"]})
    
    # Register
    response = client.post("/api/auth/register", json=test_user_data)
    if response.status_code == 200:
        return response.json()["access_token"]
    
    # Login if already exists
    response = client.post("/api/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    return response.json()["access_token"]


@pytest_asyncio.fixture
async def test_resume_pdf():
    """Sample resume PDF content (minimal text-based)."""
    # This is a minimal valid PDF structure with text
    pdf_content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources 4 0 R /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>
endobj
5 0 obj
<< >>
stream
BT
/F1 12 Tf
100 700 Td
(John Doe) Tj
0 -20 Td
(Senior Software Engineer) Tj
0 -40 Td
(Skills: Python, Java, JavaScript, React, Node.js, SQL, MongoDB) Tj
0 -20 Td
(Experience: 8 years in software development) Tj
0 -20 Td
(Education: Bachelor in Computer Science) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000214 00000 n
0000000303 00000 n
trailer
<< /Size 6 /Root 1 0 R >>
startxref
500
%%EOF"""
    return pdf_content


# ============================================================================
# AUTH TESTS
# ============================================================================

class TestAuthentication:
    """Test authentication endpoints."""
    
    def test_register_new_user(self, client, test_user_data):
        """Test user registration."""
        response = client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "full_name": "New User"
        })
        
        assert response.status_code in [200, 400]  # 200 if new, 400 if exists
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"
    
    def test_login_user(self, client, test_user_data, test_token):
        """Test user login."""
        response = client.post("/api/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_invalid_login(self, client):
        """Test login with invalid credentials."""
        response = client.post("/api/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "WrongPassword123!"
        })
        
        assert response.status_code == 401
    
    def test_get_current_user(self, client, test_token):
        """Test getting current user info."""
        headers = {"Authorization": f"Bearer {test_token}"}
        response = client.get("/api/auth/me", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "id" in data


# ============================================================================
# ANALYSIS TESTS
# ============================================================================

class TestResume:
    """Test resume analysis endpoints."""
    
    def test_analysis_normal_mode(self, client, test_token, test_resume_pdf):
        """Test resume analysis in normal mode."""
        headers = {"Authorization": f"Bearer {test_token}"}
        files = {"file": ("resume.pdf", test_resume_pdf, "application/pdf")}
        data = {"mode": "normal"}
        
        response = client.post(
            "/api/analysis/run",
            headers=headers,
            files=files,
            data=data
        )
        
        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        assert "data" in result
        
        analysis = result["data"]
        assert "match_score" in analysis
        assert "score_breakdown" in analysis
        assert "missing_skills" in analysis
        assert "ats_score" in analysis
    
    def test_analysis_job_level_mode(self, client, test_token, test_resume_pdf):
        """Test resume analysis in job-level mode."""
        headers = {"Authorization": f"Bearer {test_token}"}
        files = {"file": ("resume.pdf", test_resume_pdf, "application/pdf")}
        data = {"mode": "job-level", "job_level": "Senior"}
        
        response = client.post(
            "/api/analysis/run",
            headers=headers,
            files=files,
            data=data
        )
        
        assert response.status_code == 200
        result = response.json()
        analysis = result["data"]
        assert analysis["mode"] == "job-level"
        assert analysis["job_level"] == "Senior"
    
    def test_analysis_invalid_mode(self, client, test_token, test_resume_pdf):
        """Test analysis with invalid mode."""
        headers = {"Authorization": f"Bearer {test_token}"}
        files = {"file": ("resume.pdf", test_resume_pdf, "application/pdf")}
        data = {"mode": "invalid_mode"}
        
        response = client.post(
            "/api/analysis/run",
            headers=headers,
            files=files,
            data=data
        )
        
        assert response.status_code == 400
    
    def test_analysis_missing_job_level(self, client, test_token, test_resume_pdf):
        """Test job-level analysis without providing job_level."""
        headers = {"Authorization": f"Bearer {test_token}"}
        files = {"file": ("resume.pdf", test_resume_pdf, "application/pdf")}
        data = {"mode": "job-level"}  # Missing job_level
        
        response = client.post(
            "/api/analysis/run",
            headers=headers,
            files=files,
            data=data
        )
        
        assert response.status_code == 400
    
    def test_get_history(self, client, test_token):
        """Test getting analysis history."""
        headers = {"Authorization": f"Bearer {test_token}"}
        response = client.get("/api/analysis/history", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        
        if len(data) > 0:
            item = data[0]
            assert "id" in item
            assert "filename" in item
            assert "mode" in item
            assert "match_score" in item


# ============================================================================
# INFO & HEALTH TESTS
# ============================================================================

class TestInfo:
    """Test information endpoints."""
    
    def test_api_root(self, client):
        """Test API root endpoint."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert data["status"] == "running"
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "service" in data
        assert "database" in data
    
    def test_api_info(self, client):
        """Test detailed API info endpoint."""
        response = client.get("/info")
        
        assert response.status_code == 200
        data = response.json()
        assert "features" in data
        assert "endpoints" in data
        assert "documentation" in data


# ============================================================================
# ADMIN TESTS
# ============================================================================

@pytest_asyncio.fixture
async def admin_token(client):
    """Create admin user and get token."""
    email = "admin@example.com"
    password = "AdminPass123!"
    
    # Clean up
    await db.users.delete_one({"email": email})
    
    # Register as regular user first
    client.post("/api/auth/register", json={
        "email": email,
        "password": password,
        "full_name": "Admin User"
    })
    
    # Make admin in database
    await db.users.update_one(
        {"email": email},
        {"$set": {"is_admin": True}}
    )
    
    # Login
    response = client.post("/api/auth/login", json={
        "email": email,
        "password": password
    })
    
    return response.json()["access_token"]


class TestAdmin:
    """Test admin endpoints."""
    
    def test_stats(self, client, admin_token):
        """Test admin stats endpoint."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.get("/api/admin/stats", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "total_users" in data
        assert "total_resumes" in data
        assert "total_analyses" in data
    
    def test_skill_gaps(self, client, admin_token):
        """Test skill gaps endpoint."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.get("/api/admin/skill-gaps?top_n=5", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "count" in data
    
    def test_score_distribution(self, client, admin_token):
        """Test score distribution endpoint."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.get("/api/admin/score-distribution", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
