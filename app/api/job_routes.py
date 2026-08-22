from fastapi import APIRouter

from app.services.jd_analyzer import analyze_job_description
from app.models.api_schemas import JobAnalyzeRequest, JobAnalyzeResponse

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/analyze", response_model=JobAnalyzeResponse)
def analyze_job(request: JobAnalyzeRequest) -> JobAnalyzeResponse:
    job = analyze_job_description(request.text)
    return JobAnalyzeResponse(
        title=job.title,
        required_skills=job.required_skills,
        preferred_skills=job.preferred_skills,
        min_experience_years=job.min_experience_years,
        education_requirement=job.education_requirement,
    )
