"""
Job Description Analyzer (Phase 3).

Rule-based extraction of structured requirements from JD text. Uses the same
skills taxonomy as resume skill extraction so both sides are compared on a
consistent vocabulary.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from app.config.settings import SKILLS_TAXONOMY

NOT_SPECIFIED = "Not specified"


class JobRequirements(BaseModel):
    title: str = NOT_SPECIFIED
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    min_experience_years: float | None = None
    education_requirement: str = NOT_SPECIFIED
    raw_text: str = ""


def _find_skills_in_text(text: str) -> list[str]:
    found = []
    lower_text = text.lower()
    for skill in SKILLS_TAXONOMY:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill.lower()) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, lower_text):
            found.append(skill)
    return found


def _extract_min_experience(text: str) -> float | None:
    # Matches "2+ years", "3-5 years", "minimum 2 years", etc.
    match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:-\s*\d+\s*)?years?", text, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return None


def _extract_title(text: str) -> str:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return lines[0] if lines else NOT_SPECIFIED


def _extract_education(text: str) -> str:
    patterns = [
        r"(B\.?Tech[^.,\n]*)", r"(B\.?E\.?[^.,\n]*)", r"(Bachelor[^.,\n]*)",
        r"(M\.?Tech[^.,\n]*)", r"(Master[^.,\n]*)", r"(MCA[^.,\n]*)", r"(BCA[^.,\n]*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return NOT_SPECIFIED


def analyze_job_description(text: str, split_preferred_section: bool = True) -> JobRequirements:
    """
    Parse raw JD text into structured requirements.

    If the JD has a "preferred"/"nice to have" section, skills mentioned only
    there are classified as preferred rather than required.
    """
    if not text or not text.strip():
        return JobRequirements(raw_text=text)

    preferred_split = re.split(
        r"(?:preferred|nice[\s-]to[\s-]have|good to have)[\s:]*",
        text,
        flags=re.IGNORECASE,
        maxsplit=1,
    )
    required_section = preferred_split[0]
    preferred_section = preferred_split[1] if split_preferred_section and len(preferred_split) > 1 else ""

    required_skills = _find_skills_in_text(required_section)
    preferred_skills = [s for s in _find_skills_in_text(preferred_section) if s not in required_skills]

    return JobRequirements(
        title=_extract_title(text),
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        min_experience_years=_extract_min_experience(text),
        education_requirement=_extract_education(text),
        raw_text=text.strip(),
    )
