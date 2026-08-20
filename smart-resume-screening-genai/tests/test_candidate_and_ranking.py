"""
Tests for candidate info extraction (Phase 4) and ranking (Phase 10).
"""

from pathlib import Path

from app.services.candidate_extractor import extract_candidate_info
from app.services.jd_analyzer import analyze_job_description
from app.services.ranking_service import rank_candidates

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "sample_resumes"


def test_extracts_known_skills_from_text():
    text = "Experienced with Python, Django, PostgreSQL, and Docker."
    info = extract_candidate_info(text)
    assert "Python" in info.skills
    assert "Django" in info.skills
    assert "Docker" in info.skills


def test_does_not_invent_skills_not_present():
    text = "I am a great communicator and team player."
    info = extract_candidate_info(text)
    assert info.skills == []


def test_extracts_explicit_years_of_experience():
    text = "I have 4 years of experience in backend development."
    info = extract_candidate_info(text)
    assert info.total_experience_years == 4.0


def test_detects_projects_section():
    text = "PROJECTS\nBuilt an inventory system using Java and Spring Boot."
    info = extract_candidate_info(text)
    assert info.has_projects_section is True


def test_empty_text_returns_defaults_not_crash():
    info = extract_candidate_info("")
    assert info.skills == []
    assert info.education == "Not specified"


def test_ranking_orders_candidates_by_score_descending():
    jd = analyze_job_description(
        "Backend Developer\nRequired: Java, Spring Boot, PostgreSQL, Docker\n"
        "2+ years of experience. B.Tech in Computer Science."
    )
    files = [
        SAMPLES_DIR / "rahul_sharma.docx",
        SAMPLES_DIR / "priya_singh_minimal.docx",
    ]
    results = rank_candidates(files, jd)
    scores = [r.score.final_score for r in results]
    assert scores == sorted(scores, reverse=True)


def test_ranking_never_auto_rejects_or_hires():
    # Spec requirement: this is decision-support only, never a hire/reject verdict.
    jd = analyze_job_description("Required: Python")
    results = rank_candidates([SAMPLES_DIR / "priya_singh_minimal.docx"], jd)
    for r in results:
        assert r.score.recommendation in (
            "Strong Match", "Good Match", "Moderate Match", "Weak Match"
        )
