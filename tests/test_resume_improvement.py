"""
Tests for Phase 14 (resume improvement) and Phase 15 (database).
"""

import os

from app.services.resume_improvement_service import suggest_resume_improvements


def test_flags_missing_summary_section():
    text = "SKILLS\nPython, Django\n\nEXPERIENCE\nDeveloper at X"
    result = suggest_resume_improvements(text, ["Python", "Django"])
    assert any("summary" in w.lower() for w in result.weak_sections)


def test_flags_missing_projects_section():
    text = "SUMMARY\nExperienced developer.\n\nSKILLS\nPython"
    result = suggest_resume_improvements(text, ["Python"])
    assert any("project" in w.lower() for w in result.weak_sections)


def test_does_not_flag_well_structured_resume():
    text = (
        "SUMMARY\nExperienced backend developer.\n\n"
        "PROJECTS\nBuilt an API that reduced load time by 30% and handled 500+ requests/day.\n\n"
        "SKILLS\nPython, Django, PostgreSQL, Docker, Git, REST APIs"
    )
    result = suggest_resume_improvements(text, ["Python", "Django", "PostgreSQL", "Docker", "Git", "REST APIs"])
    assert result.resume_score >= 85


def test_never_invents_qualifications():
    # Rule-based fallback must only describe structure, never add skills the
    # candidate doesn't have.
    text = "SKILLS\nPython"
    result = suggest_resume_improvements(text, ["Python"])
    all_text = " ".join(result.ats_recommendations + result.weak_sections + [result.summary_feedback])
    assert "Kubernetes" not in all_text
    assert "AWS Certified" not in all_text


def test_uses_rule_based_fallback_when_no_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = suggest_resume_improvements("SKILLS\nPython", ["Python"])
    assert result.source == "rule_based_fallback"
