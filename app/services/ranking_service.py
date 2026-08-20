"""
Ranking Engine (Phase 10) + pipeline orchestration.

Ties together: resume parsing -> candidate extraction -> JD analysis ->
semantic matching -> scoring -> GenAI analysis -> ranked output.
This is the single function the Streamlit UI (and later, the FastAPI routes)
calls.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from app.services.resume_parser import parse_resume
from app.services.candidate_extractor import extract_candidate_info
from app.services.jd_analyzer import JobRequirements
from app.services.embedding_service import semantic_similarity
from app.services.scoring_service import calculate_score, ScoreBreakdown
from app.services.ai_service import analyze_candidate, CandidateAnalysis


class CandidateResult(BaseModel):
    filename: str
    name: str
    email: str
    phone: str
    matched_skills: list[str]
    missing_skills: list[str]
    score: ScoreBreakdown
    analysis: CandidateAnalysis


def evaluate_candidate(file_path: str | Path, job: JobRequirements) -> CandidateResult:
    parsed = parse_resume(file_path)
    extracted = extract_candidate_info(parsed.raw_text)

    matched_skills = [s for s in job.required_skills if s in extracted.skills]
    missing_skills = [s for s in job.required_skills if s not in extracted.skills]

    sim_score = semantic_similarity(parsed.raw_text, job.raw_text)

    score = calculate_score(
        matched_skills=matched_skills,
        required_skills=job.required_skills,
        semantic_similarity_score=sim_score,
        candidate_experience_years=extracted.total_experience_years,
        required_experience_years=job.min_experience_years,
        has_projects_section=extracted.has_projects_section,
        candidate_education=extracted.education,
        required_education=job.education_requirement,
        certifications_count=len(extracted.certifications),
    )

    analysis = analyze_candidate(
        candidate_name=parsed.contact.name,
        resume_text=parsed.raw_text,
        jd_text=job.raw_text,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        semantic_score=sim_score,
        experience_years=extracted.total_experience_years,
    )

    return CandidateResult(
        filename=parsed.source_filename,
        name=parsed.contact.name,
        email=parsed.contact.email,
        phone=parsed.contact.phone,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        score=score,
        analysis=analysis,
    )


def rank_candidates(file_paths: list[str | Path], job: JobRequirements) -> list[CandidateResult]:
    results = [evaluate_candidate(fp, job) for fp in file_paths]
    return sorted(results, key=lambda r: r.score.final_score, reverse=True)
