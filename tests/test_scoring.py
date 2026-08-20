"""
Tests for the scoring engine (Phase 9). Pure logic — no LLM, no file I/O.
"""

import pytest

from app.services.scoring_service import calculate_score
from app.config.settings import SCORING_WEIGHTS


def test_weights_sum_to_one():
    assert abs(sum(SCORING_WEIGHTS.values()) - 1.0) < 1e-6


def test_perfect_candidate_scores_high():
    result = calculate_score(
        matched_skills=["Java", "Spring Boot", "PostgreSQL"],
        required_skills=["Java", "Spring Boot", "PostgreSQL"],
        semantic_similarity_score=90.0,
        candidate_experience_years=5.0,
        required_experience_years=2.0,
        has_projects_section=True,
        candidate_education="B.Tech Computer Science",
        required_education="B.Tech Computer Science",
        certifications_count=2,
    )
    assert result.final_score >= 85
    assert result.recommendation == "Strong Match"


def test_no_matching_skills_scores_low():
    result = calculate_score(
        matched_skills=[],
        required_skills=["Java", "Spring Boot"],
        semantic_similarity_score=5.0,
        candidate_experience_years=None,
        required_experience_years=3.0,
        has_projects_section=False,
        candidate_education="Not specified",
        required_education="B.Tech",
        certifications_count=0,
    )
    assert result.final_score < 50
    assert result.recommendation in ("Weak Match", "Moderate Match")


def test_no_required_skills_does_not_penalize():
    # If JD lists no required skills, skills component shouldn't drag the score to 0
    result = calculate_score(
        matched_skills=[],
        required_skills=[],
        semantic_similarity_score=50.0,
        candidate_experience_years=2.0,
        required_experience_years=None,
        has_projects_section=True,
        candidate_education="Not specified",
        required_education="Not specified",
        certifications_count=0,
    )
    assert result.skills == 100.0


def test_missing_experience_is_not_treated_as_zero():
    # Unknown experience should be penalized less harshly than "0 years"
    result = calculate_score(
        matched_skills=["Python"],
        required_skills=["Python"],
        semantic_similarity_score=60.0,
        candidate_experience_years=None,
        required_experience_years=3.0,
        has_projects_section=True,
        candidate_education="Not specified",
        required_education="Not specified",
        certifications_count=0,
    )
    assert result.experience == 50.0  # neutral placeholder, not 0


def test_recommendation_thresholds_are_monotonic():
    low = calculate_score(
        matched_skills=[], required_skills=["X"], semantic_similarity_score=0,
        candidate_experience_years=0, required_experience_years=5,
        has_projects_section=False, candidate_education="Not specified",
        required_education="Not specified", certifications_count=0,
    )
    high = calculate_score(
        matched_skills=["X"], required_skills=["X"], semantic_similarity_score=95,
        candidate_experience_years=10, required_experience_years=2,
        has_projects_section=True, candidate_education="B.Tech",
        required_education="B.Tech", certifications_count=3,
    )
    assert high.final_score > low.final_score
