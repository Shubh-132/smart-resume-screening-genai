"""
GenAI Candidate Analysis Service (Phase 8).

If ANTHROPIC_API_KEY is set, this calls Claude for a qualitative analysis.
If no key is present, falls back to a rule-based explanation built from the
scoring components — so the app is fully demoable without any API key.

Per project spec: the LLM (or fallback) NEVER makes the final hiring
decision or numeric score. It only explains what the scoring engine already
computed.
"""

from __future__ import annotations

import os

from pydantic import BaseModel

from app.config.settings import ANTHROPIC_API_KEY_ENV


class CandidateAnalysis(BaseModel):
    overall_assessment: str
    strengths: list[str]
    missing_skills: list[str]
    concerns: list[str]
    source: str  # "llm" or "rule_based_fallback"


def _rule_based_analysis(
    candidate_name: str,
    matched_skills: list[str],
    missing_skills: list[str],
    semantic_score: float,
    experience_years: float | None,
) -> CandidateAnalysis:
    if matched_skills:
        strengths = [f"Demonstrated experience with {', '.join(matched_skills[:5])}"]
    else:
        strengths = ["No directly matching required skills were found in the resume."]

    if semantic_score >= 70:
        assessment = (
            f"{candidate_name}'s resume shows strong contextual overlap with the job description "
            f"({semantic_score:.0f}% textual similarity), alongside {len(matched_skills)} matched skill(s)."
        )
    elif semantic_score >= 40:
        assessment = (
            f"{candidate_name}'s resume shows moderate overlap with the job description "
            f"({semantic_score:.0f}% textual similarity). Some relevant experience is present, "
            f"but the alignment is not comprehensive."
        )
    else:
        assessment = (
            f"{candidate_name}'s resume shows limited overlap with the job description "
            f"({semantic_score:.0f}% textual similarity)."
        )

    concerns = []
    if missing_skills:
        concerns.append(f"Missing required skills: {', '.join(missing_skills)}")
    if experience_years is None:
        concerns.append("Total years of experience could not be reliably determined from the resume text.")

    return CandidateAnalysis(
        overall_assessment=assessment,
        strengths=strengths,
        missing_skills=missing_skills,
        concerns=concerns,
        source="rule_based_fallback",
    )


def analyze_candidate(
    candidate_name: str,
    resume_text: str,
    jd_text: str,
    matched_skills: list[str],
    missing_skills: list[str],
    semantic_score: float,
    experience_years: float | None,
) -> CandidateAnalysis:
    """
    Produce a structured qualitative analysis of a candidate against a JD.
    Automatically uses Claude if ANTHROPIC_API_KEY is configured; otherwise
    falls back to a transparent rule-based explanation.
    """
    api_key = os.environ.get(ANTHROPIC_API_KEY_ENV)

    if not api_key:
        return _rule_based_analysis(
            candidate_name, matched_skills, missing_skills, semantic_score, experience_years
        )

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""You are assisting a recruiter. Analyze this candidate against the job description.
Return your answer as plain text with these exact section headers:
Overall Assessment:
Strengths:
Missing Skills:
Concerns:

Job Description:
{jd_text[:3000]}

Candidate Resume:
{resume_text[:3000]}

Matched skills already computed: {', '.join(matched_skills) or 'none'}
Missing required skills already computed: {', '.join(missing_skills) or 'none'}

Do not assign a numeric score or make a hiring decision — only explain."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text

        def _section(header: str) -> str:
            import re
            match = re.search(rf"{header}:(.*?)(?:\n[A-Z][a-z]+ ?[A-Za-z]*:|$)", text, re.DOTALL)
            return match.group(1).strip() if match else ""

        overall = _section("Overall Assessment") or text[:300]
        strengths_raw = _section("Strengths")
        missing_raw = _section("Missing Skills")
        concerns_raw = _section("Concerns")

        def _to_list(raw: str) -> list[str]:
            items = [l.strip("-• ").strip() for l in raw.splitlines() if l.strip()]
            return items or ([raw.strip()] if raw.strip() else [])

        return CandidateAnalysis(
            overall_assessment=overall,
            strengths=_to_list(strengths_raw) or ["See overall assessment."],
            missing_skills=_to_list(missing_raw) or missing_skills,
            concerns=_to_list(concerns_raw),
            source="llm",
        )
    except Exception:
        # Never let an API/network failure break the pipeline — fall back gracefully.
        return _rule_based_analysis(
            candidate_name, matched_skills, missing_skills, semantic_score, experience_years
        )
