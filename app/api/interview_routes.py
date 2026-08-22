from fastapi import APIRouter
from pydantic import BaseModel

from app.services.interview_service import generate_interview_questions

router = APIRouter(prefix="/api/interview", tags=["interview"])


class InterviewRequest(BaseModel):
    candidate_name: str
    resume_text: str
    jd_text: str
    matched_skills: list[str]


@router.post("/questions")
def get_interview_questions(request: InterviewRequest):
    questions = generate_interview_questions(
        candidate_name=request.candidate_name,
        resume_text=request.resume_text,
        jd_text=request.jd_text,
        matched_skills=request.matched_skills,
    )
    return questions.model_dump()
