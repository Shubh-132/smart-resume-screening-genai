"""
Tests for the JD analyzer (Phase 3). Pure regex/rule-based logic.
"""

from app.services.jd_analyzer import analyze_job_description


def test_extracts_required_skills():
    jd = "Required: Java, Spring Boot, PostgreSQL, Docker"
    job = analyze_job_description(jd)
    assert "Java" in job.required_skills
    assert "Spring Boot" in job.required_skills
    assert "Docker" in job.required_skills


def test_separates_preferred_from_required():
    jd = "Required: Java, Spring Boot\nPreferred: AWS, Kubernetes"
    job = analyze_job_description(jd)
    assert "Java" in job.required_skills
    assert "AWS" not in job.required_skills
    assert "AWS" in job.preferred_skills


def test_extracts_min_experience():
    jd = "We need a candidate with 3+ years of experience in backend development."
    job = analyze_job_description(jd)
    assert job.min_experience_years == 3.0


def test_extracts_education_requirement():
    jd = "B.Tech in Computer Science or related field required."
    job = analyze_job_description(jd)
    assert "B.Tech" in job.education_requirement


def test_empty_jd_does_not_crash():
    job = analyze_job_description("")
    assert job.required_skills == []
    assert job.min_experience_years is None


def test_no_skills_found_returns_empty_list_not_error():
    job = analyze_job_description("We are hiring a great team player with good communication.")
    assert job.required_skills == []
