"""
Persistence Service (Phase 15 continued).

Bridges the in-memory pipeline objects (JobRequirements, CandidateResult)
into database rows. Kept separate from the scoring/ranking logic so those
stay testable without a database.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.database import JobModel, CandidateModel, AnalysisModel
from app.services.jd_analyzer import JobRequirements
from app.services.ranking_service import CandidateResult


def save_job(db: Session, job: JobRequirements) -> JobModel:
    job_row = JobModel(
        title=job.title,
        raw_text=job.raw_text,
        required_skills=",".join(job.required_skills),
        preferred_skills=",".join(job.preferred_skills),
        min_experience_years=job.min_experience_years,
        education_requirement=job.education_requirement,
    )
    db.add(job_row)
    db.commit()
    db.refresh(job_row)
    return job_row


def save_candidate_result(db: Session, job_row: JobModel, result: CandidateResult) -> AnalysisModel:
    candidate_row = CandidateModel(
        name=result.name,
        email=result.email,
        resume_filename=result.filename,
    )
    db.add(candidate_row)
    db.commit()
    db.refresh(candidate_row)

    analysis_row = AnalysisModel(
        candidate_id=candidate_row.id,
        job_id=job_row.id,
        final_score=result.score.final_score,
        skill_score=result.score.skills,
        semantic_score=result.score.semantic,
        experience_score=result.score.experience,
        project_score=result.score.projects,
        education_score=result.score.education,
        certification_score=result.score.certifications,
        responsibility_score=result.score.responsibilities,
        recommendation=result.score.recommendation,
    )
    db.add(analysis_row)
    db.commit()
    db.refresh(analysis_row)
    return analysis_row
