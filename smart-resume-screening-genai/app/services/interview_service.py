"""
AI Interview Question Generator (Phase 13).

Same pattern as ai_service.py: uses Claude if ANTHROPIC_API_KEY is set,
otherwise falls back to a rule-based generator built from the candidate's
matched skills and detected projects — so this feature works with zero
API key configured.
"""

from __future__ import annotations

import os

from pydantic import BaseModel

from app.config.settings import ANTHROPIC_API_KEY_ENV

# A small bank of solid, skill-specific technical questions used by the
# rule-based fallback. Not exhaustive, but covers common resume skills.
SKILL_QUESTION_BANK = {
    "Java": "Can you explain the difference between an interface and an abstract class in Java?",
    "Spring Boot": "How does Spring Boot's dependency injection work, and why is it useful?",
    "Python": "What's the difference between a list and a generator in Python, and when would you use each?",
    "Django": "How does Django's ORM handle database migrations?",
    "FastAPI": "How would you handle request validation in FastAPI?",
    "React": "How do you manage state across deeply nested components in React?",
    "Docker": "What's the difference between a Docker image and a container?",
    "AWS": "Which AWS services have you used for deploying a backend application, and why those?",
    "PostgreSQL": "How would you optimize a slow-running SQL query?",
    "REST APIs": "What makes an API RESTful, and what are common violations of REST principles?",
    "Machine Learning": "How do you decide which evaluation metric to use for a classification problem?",
    "Docker Kubernetes": "How does Kubernetes handle scaling and self-healing of containers?",
}

GENERIC_BEHAVIORAL_QUESTIONS = [
    "Tell me about a time you disagreed with a technical decision. How did you handle it?",
    "Describe a project that didn't go as planned. What did you learn?",
    "How do you prioritize tasks when working on multiple deadlines at once?",
]

GENERIC_EXPERIENCE_QUESTIONS = [
    "Walk me through the most technically challenging problem you've solved recently.",
    "How do you approach debugging an issue you've never seen before?",
]


class InterviewQuestions(BaseModel):
    technical: list[str]
    project: list[str]
    experience: list[str]
    behavioral: list[str]
    source: str  # "llm" or "rule_based_fallback"


def _rule_based_questions(matched_skills: list[str], resume_text: str) -> InterviewQuestions:
    technical = [SKILL_QUESTION_BANK[s] for s in matched_skills if s in SKILL_QUESTION_BANK]
    if not technical:
        technical = ["Walk me through the technical stack you're most comfortable with and why."]

    project_questions = []
    if "PROJECTS" in resume_text.upper():
        project_questions = [
            "Pick one project from your resume — what was the hardest technical decision you made in it?",
            "If you were to rebuild that project today, what would you do differently?",
        ]
    else:
        project_questions = ["Describe a personal or academic project you're proud of."]

    return InterviewQuestions(
        technical=technical[:5],
        project=project_questions,
        experience=GENERIC_EXPERIENCE_QUESTIONS,
        behavioral=GENERIC_BEHAVIORAL_QUESTIONS,
        source="rule_based_fallback",
    )


def generate_interview_questions(
    candidate_name: str,
    resume_text: str,
    jd_text: str,
    matched_skills: list[str],
) -> InterviewQuestions:
    api_key = os.environ.get(ANTHROPIC_API_KEY_ENV)

    if not api_key:
        return _rule_based_questions(matched_skills, resume_text)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""Generate interview questions for this candidate based on their resume and the job description.
Return exactly these section headers followed by 2-4 questions each:
Technical:
Project:
Experience:
Behavioral:

Job Description:
{jd_text[:2000]}

Candidate Resume:
{resume_text[:2000]}"""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text

        import re

        def _section(header: str) -> list[str]:
            match = re.search(rf"{header}:(.*?)(?:\n[A-Z][a-z]+:|$)", text, re.DOTALL)
            if not match:
                return []
            return [l.strip("-• ").strip() for l in match.group(1).splitlines() if l.strip()]

        return InterviewQuestions(
            technical=_section("Technical") or ["N/A"],
            project=_section("Project") or ["N/A"],
            experience=_section("Experience") or ["N/A"],
            behavioral=_section("Behavioral") or ["N/A"],
            source="llm",
        )
    except Exception:
        return _rule_based_questions(matched_skills, resume_text)
