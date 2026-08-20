"""
AI Resume Improvement Service (Phase 14).

Analyzes a candidate's own resume and suggests improvements: weak sections,
missing common ATS keywords, and general resume-writing feedback. Same
LLM + rule-based-fallback pattern as the rest of the project.

CRITICAL: never fabricates qualifications, experience, or achievements the
candidate doesn't have. Suggestions describe *how* to present real
experience better — they never invent new experience.
"""

from __future__ import annotations

import os
import re

from pydantic import BaseModel

from app.config.settings import ANTHROPIC_API_KEY_ENV, SKILLS_TAXONOMY


class ResumeImprovementSuggestions(BaseModel):
    resume_score: int  # 0-100, a rough completeness/ATS-friendliness score
    weak_sections: list[str]
    missing_common_skills: list[str]
    ats_recommendations: list[str]
    summary_feedback: str
    source: str  # "llm" or "rule_based_fallback"


def _has_quantified_achievements(text: str) -> bool:
    # Looks for numbers/percentages near action verbs - a common ATS/recruiter signal
    return bool(re.search(r"\d+%|\d+x\b|\$\d+|\b\d{2,}\+?\s*(users|clients|requests|records)", text, re.IGNORECASE))


def _rule_based_suggestions(resume_text: str, candidate_skills: list[str]) -> ResumeImprovementSuggestions:
    weak_sections = []
    ats_recommendations = []
    score = 100

    if not re.search(r"\bsummary\b|\bobjective\b|\bprofile\b", resume_text, re.IGNORECASE):
        weak_sections.append("No professional summary/objective section found at the top of the resume.")
        ats_recommendations.append("Add a 2-3 line professional summary at the top stating your role and core strengths.")
        score -= 15

    if not re.search(r"\bprojects?\b", resume_text, re.IGNORECASE):
        weak_sections.append("No dedicated Projects section found.")
        ats_recommendations.append("Add a Projects section — even academic or personal projects strengthen a resume significantly.")
        score -= 15

    if not _has_quantified_achievements(resume_text):
        weak_sections.append("Achievements aren't quantified with numbers or metrics.")
        ats_recommendations.append(
            "Where accurate, add measurable outcomes to your bullet points "
            "(e.g. 'reduced load time by 30%', 'handled 500+ requests/day') — "
            "only if these are things you can factually support."
        )
        score -= 15

    if len(candidate_skills) < 5:
        weak_sections.append("Fewer than 5 recognizable technical skills were detected.")
        ats_recommendations.append("List specific tools/technologies by name rather than general phrases like 'various programming languages'.")
        score -= 10

    missing_common = [s for s in ["Git", "SQL", "REST APIs"] if s not in candidate_skills]

    score = max(score, 30)

    if score >= 85:
        feedback = "This resume is well-structured with clear sections and specific, ATS-friendly detail."
    elif score >= 60:
        feedback = "This resume has a solid foundation but is missing a few sections/details that would strengthen it for ATS screening."
    else:
        feedback = "This resume would benefit from more structure and specific detail before submitting to ATS-screened roles."

    return ResumeImprovementSuggestions(
        resume_score=score,
        weak_sections=weak_sections or ["No major structural weaknesses detected."],
        missing_common_skills=missing_common,
        ats_recommendations=ats_recommendations or ["Resume structure looks solid — no major ATS gaps detected."],
        summary_feedback=feedback,
        source="rule_based_fallback",
    )


def suggest_resume_improvements(resume_text: str, candidate_skills: list[str]) -> ResumeImprovementSuggestions:
    api_key = os.environ.get(ANTHROPIC_API_KEY_ENV)

    if not api_key or not resume_text.strip():
        return _rule_based_suggestions(resume_text, candidate_skills)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""Review this resume and suggest improvements. Do NOT invent any qualifications,
experience, or achievements the candidate doesn't already state. Only suggest how to
present existing content better.

Return exactly these section headers:
Score: (a number 0-100)
Weak Sections:
ATS Recommendations:
Summary Feedback:

Resume:
{resume_text[:3000]}"""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text

        score_match = re.search(r"Score:\s*(\d+)", text)
        score = int(score_match.group(1)) if score_match else 60

        def _section(header: str) -> list[str]:
            match = re.search(rf"{header}:(.*?)(?:\n[A-Z][a-z]+ ?[A-Za-z]*:|$)", text, re.DOTALL)
            if not match:
                return []
            return [l.strip("-• ").strip() for l in match.group(1).splitlines() if l.strip()]

        summary_match = re.search(r"Summary Feedback:(.*)", text, re.DOTALL)
        summary = summary_match.group(1).strip() if summary_match else text[:300]

        return ResumeImprovementSuggestions(
            resume_score=max(0, min(100, score)),
            weak_sections=_section("Weak Sections") or ["See summary feedback."],
            missing_common_skills=[s for s in ["Git", "SQL", "REST APIs"] if s not in candidate_skills],
            ats_recommendations=_section("ATS Recommendations") or ["See summary feedback."],
            summary_feedback=summary,
            source="llm",
        )
    except Exception:
        return _rule_based_suggestions(resume_text, candidate_skills)
