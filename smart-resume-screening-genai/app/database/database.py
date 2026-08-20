"""
Database layer (Phase 15).

SQLite by default (per spec), architecture kept ready for PostgreSQL —
swapping DATABASE_URL in .env to a postgres:// URL is the only change
needed, since SQLAlchemy abstracts the rest.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./app/database/resume_screening.db")

# check_same_thread=False is needed for SQLite when used from Streamlit's
# threaded request handling; harmless for other DB backends.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class JobModel(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Not specified")
    raw_text = Column(Text)
    required_skills = Column(Text)  # comma-separated
    preferred_skills = Column(Text)  # comma-separated
    min_experience_years = Column(Float, nullable=True)
    education_requirement = Column(String, default="Not specified")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    analyses = relationship("AnalysisModel", back_populates="job")


class CandidateModel(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="Not specified")
    email = Column(String, default="Not specified")
    resume_filename = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    analyses = relationship("AnalysisModel", back_populates="candidate")


class AnalysisModel(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))

    final_score = Column(Float)
    skill_score = Column(Float)
    semantic_score = Column(Float)
    experience_score = Column(Float)
    project_score = Column(Float)
    education_score = Column(Float)
    certification_score = Column(Float)
    responsibility_score = Column(Float)
    recommendation = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    job = relationship("JobModel", back_populates="analyses")
    candidate = relationship("CandidateModel", back_populates="analyses")


def init_db() -> None:
    """Create all tables if they don't already exist. Safe to call repeatedly."""
    os.makedirs(os.path.dirname(DATABASE_URL.replace("sqlite:///", "")) or ".", exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_session():
    """Yield a DB session; use as a context manager or with FastAPI's Depends()."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
