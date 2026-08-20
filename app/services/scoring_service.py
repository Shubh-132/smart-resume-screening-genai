"""
Scoring Engine (Phase 9).

Pure, deterministic, and fully testable without calling any LLM or API.
Weights are pulled from central config — never hardcoded here.
"""

from __future__ import annotations

from pydantic import BaseModel

from app.config.settings import SCORING_WEIGHTS, RECOMMENDATION_THRESHOLDS


class ScoreBreakdown(BaseModel):
    skills: float
    semantic: float
    experience: float
    projects: float
    education: float
    certifications: float
    responsibilities: float
    final_score: float
    recommendation: str


def _score_skills(matched: list[str], required: list[str]) -> float:
    if not required:
        return 100.0  # no requirements specified -> can't penalize
    return round(100.0 * len(matched) / len(required), 2)


def _score_experience(candidate_years: float | None, required_years: float | None) -> float:
    if required_years is None or required_years == 0:
        return 100.0
    if candidate_years is None:
        return 50.0  # unknown, not zero — avoid unfairly penalizing to 0
    return round(min(100.0, 100.0 * candidate_years / required_years), 2)


def _score_education(candidate_education: str, required_education: str) -> float:
    if required_education == "Not specified":
        return 100.0
    if candidate_education == "Not specified":
        return 50.0
    return 100.0 if candidate_education.lower()[:2] == required_education.lower()[:2] else 60.0


def _recommendation_for(score: float) -> str:
    for label, threshold in RECOMMENDATION_THRESHOLDS.items():
        if score >= threshold:
            return label
    return "Weak Match"


def calculate_score(
    matched_skills: list[str],
    required_skills: list[str],
    semantic_similarity_score: float,
    candidate_experience_years: float | None,
    required_experience_years: float | None,
    has_projects_section: bool,
    candidate_education: str,
    required_education: str,
    certifications_count: int,
) -> ScoreBreakdown:
    skills_score = _score_skills(matched_skills, required_skills)
    experience_score = _score_experience(candidate_experience_years, required_experience_years)
    projects_score = 100.0 if has_projects_section else 40.0
    education_score = _score_education(candidate_education, required_education)
    certifications_score = min(100.0, certifications_count * 50.0) if certifications_count else 0.0
    responsibilities_score = semantic_similarity_score  # proxy: same textual overlap signal

    final = (
        skills_score * SCORING_WEIGHTS["skills"]
        + semantic_similarity_score * SCORING_WEIGHTS["semantic"]
        + experience_score * SCORING_WEIGHTS["experience"]
        + projects_score * SCORING_WEIGHTS["projects"]
        + education_score * SCORING_WEIGHTS["education"]
        + certifications_score * SCORING_WEIGHTS["certifications"]
        + responsibilities_score * SCORING_WEIGHTS["responsibilities"]
    )
    final = round(final, 2)

    return ScoreBreakdown(
        skills=skills_score,
        semantic=semantic_similarity_score,
        experience=experience_score,
        projects=projects_score,
        education=education_score,
        certifications=certifications_score,
        responsibilities=responsibilities_score,
        final_score=final,
        recommendation=_recommendation_for(final),
    )
