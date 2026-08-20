"""
Tests for the database layer (Phase 15). Uses an isolated in-memory SQLite
DB per test run so it never touches the real app database file.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.database import Base, JobModel, CandidateModel, AnalysisModel
from app.database.persistence import save_job, save_candidate_result
from app.services.jd_analyzer import analyze_job_description
from app.services.ranking_service import rank_candidates

from pathlib import Path

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "data" / "sample_resumes"


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)
    session = TestSession()
    yield session
    session.close()


def test_save_job_persists_required_fields(db_session):
    job = analyze_job_description("Required: Java, Spring Boot\n2+ years experience.")
    job_row = save_job(db_session, job)

    assert job_row.id is not None
    assert "Java" in job_row.required_skills
    assert job_row.min_experience_years == 2.0


def test_save_candidate_result_links_to_job(db_session):
    job = analyze_job_description("Required: Python, Django")
    job_row = save_job(db_session, job)

    results = rank_candidates([SAMPLES_DIR / "neha_gupta.docx"], job)
    analysis_row = save_candidate_result(db_session, job_row, results[0])

    assert analysis_row.job_id == job_row.id
    assert analysis_row.final_score == results[0].score.final_score

    candidate_count = db_session.query(CandidateModel).count()
    assert candidate_count == 1
