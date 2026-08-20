"""
Candidate Information Extraction (Phase 4).

Extracts skills, education, and experience signals from the raw resume text
produced by the Phase 2 parser. Uses the same keyword taxonomy as the JD
analyzer so both sides compare on consistent vocabulary. Never invents data —
anything not found stays "Not specified" or an empty list.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from app.config.settings import SKILLS_TAXONOMY

NOT_SPECIFIED = "Not specified"


class ExtractedCandidateInfo(BaseModel):
    skills: list[str] = Field(default_factory=list)
    education: str = NOT_SPECIFIED
    total_experience_years: float | None = None
    has_projects_section: bool = False
    certifications: list[str] = Field(default_factory=list)


def _find_skills(text: str) -> list[str]:
    found = []
    lower_text = text.lower()
    for skill in SKILLS_TAXONOMY:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill.lower()) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, lower_text):
            found.append(skill)
    return found


def _extract_education(text: str) -> str:
    patterns = [
        r"(B\.?Tech[^\n,.]*)", r"(B\.?E\.?[^\n,.]*)", r"(Bachelor[^\n,.]*)",
        r"(M\.?Tech[^\n,.]*)", r"(Master[^\n,.]*)", r"(MCA[^\n,.]*)", r"(BCA[^\n,.]*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return NOT_SPECIFIED


def _extract_total_experience(text: str) -> float | None:
    """
    Best-effort: sums explicit 'X years' mentions found near experience
    keywords, or picks up an explicit 'X years of experience' statement.
    This is a heuristic — Phase 8 GenAI analysis can refine it further.
    """
    explicit = re.search(r"(\d+(?:\.\d+)?)\+?\s*years?\s+of\s+experience", text, re.IGNORECASE)
    if explicit:
        return float(explicit.group(1))

    # Fallback: look for a "Present" duration, count as experience found but unquantified
    if re.search(r"\bPresent\b", text):
        return None
    return None


def _extract_certifications(text: str) -> list[str]:
    certs = []
    for match in re.finditer(r"(AWS Certified[^\n,.]*|Google Cloud Certified[^\n,.]*|PMP\b|Scrum Master[^\n,.]*)", text, re.IGNORECASE):
        certs.append(match.group(1).strip())
    return list(dict.fromkeys(certs))  # dedupe, preserve order


def extract_candidate_info(raw_text: str) -> ExtractedCandidateInfo:
    if not raw_text or not raw_text.strip():
        return ExtractedCandidateInfo()

    return ExtractedCandidateInfo(
        skills=_find_skills(raw_text),
        education=_extract_education(raw_text),
        total_experience_years=_extract_total_experience(raw_text),
        has_projects_section=bool(re.search(r"\bprojects?\b", raw_text, re.IGNORECASE)),
        certifications=_extract_certifications(raw_text),
    )
