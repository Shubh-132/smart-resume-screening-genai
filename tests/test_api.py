"""
Tests for the FastAPI layer (Phase 16). Uses FastAPI's TestClient — no
running server needed.
"""

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "sample_resumes"


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_job_analyze_endpoint():
    response = client.post("/api/jobs/analyze", json={"text": "Required: Python, Django"})
    assert response.status_code == 200
    body = response.json()
    assert "Python" in body["required_skills"]


def test_resume_upload_endpoint():
    with open(SAMPLES_DIR / "rahul_sharma.docx", "rb") as f:
        response = client.post(
            "/api/resumes/upload",
            files={"file": ("rahul_sharma.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        )
    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Sharma"


def test_resume_upload_rejects_bad_extension():
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("resume.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400


def test_candidate_rank_endpoint():
    with open(SAMPLES_DIR / "aman_verma.docx", "rb") as f:
        response = client.post(
            "/api/candidates/rank",
            data={"job_description": "Required: Java, Spring Boot"},
            files=[("files", ("aman_verma.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"))],
        )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["name"] == "Aman Verma"


def test_interview_questions_endpoint():
    response = client.post("/api/interview/questions", json={
        "candidate_name": "Test Candidate",
        "resume_text": "PROJECTS section",
        "jd_text": "Java required",
        "matched_skills": ["Java"],
    })
    assert response.status_code == 200
    assert "technical" in response.json()
