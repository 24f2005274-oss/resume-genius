"""Tests for job application endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.fixture
def auth_token():
    """Create a user and return authentication token."""
    # Signup
    client.post(
        "/api/v1/auth/signup",
        json={
            "email": "jobsuser@example.com",
            "password": "password123",
            "full_name": "Jobs User"
        }
    )
    # Login
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "jobsuser@example.com",
            "password": "password123"
        }
    )
    return response.json()["access_token"]


def test_create_job_application(auth_token):
    """Test creating a job application."""
    response = client.post(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Tech Corp",
            "role_title": "Senior Developer",
            "job_link": "https://example.com/job/123",
            "status": "applied"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["company_name"] == "Tech Corp"
    assert data["role_title"] == "Senior Developer"
    assert "id" in data


def test_get_job_applications(auth_token):
    """Test retrieving job applications."""
    # Create some job applications
    client.post(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Company A",
            "role_title": "Developer",
            "job_link": "https://example.com/job/1",
            "status": "applied"
        }
    )
    client.post(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Company B",
            "role_title": "Designer",
            "job_link": "https://example.com/job/2",
            "status": "interviewed"
        }
    )
    
    # Get all job applications
    response = client.get(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    companies = [job["company_name"] for job in data]
    assert "Company A" in companies
    assert "Company B" in companies


def test_update_job_application(auth_token):
    """Test updating a job application."""
    # Create a job application
    create_response = client.post(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Original Company",
            "role_title": "Developer",
            "job_link": "https://example.com/job/1",
            "status": "applied"
        }
    )
    job_id = create_response.json()["id"]
    
    # Update it
    response = client.put(
        f"/api/v1/jobs/{job_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Updated Company",
            "role_title": "Senior Developer",
            "job_link": "https://example.com/job/1",
            "status": "interviewed"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["company_name"] == "Updated Company"
    assert data["role_title"] == "Senior Developer"
    assert data["status"] == "interviewed"


def test_delete_job_application(auth_token):
    """Test deleting a job application."""
    # Create a job application
    create_response = client.post(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "company_name": "Company to Delete",
            "role_title": "Developer",
            "job_link": "https://example.com/job/1",
            "status": "applied"
        }
    )
    job_id = create_response.json()["id"]
    
    # Delete it
    response = client.delete(
        f"/api/v1/jobs/{job_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    
    # Verify it's deleted by trying to get it from the list
    get_response = client.get(
        "/api/v1/jobs/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    jobs = get_response.json()
    job_ids = [job["id"] for job in jobs]
    assert job_id not in job_ids


def test_unauthorized_access():
    """Test accessing endpoints without authentication."""
    response = client.get("/api/v1/jobs/")
    assert response.status_code == 403
