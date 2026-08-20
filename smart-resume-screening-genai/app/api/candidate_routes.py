import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form

from app.services.jd_analyzer import analyze_job_description
from app.services.ranking_service import rank_candidates
from app.models.api_schemas import CandidateResultResponse, ScoreBreakdownResponse

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("/rank", response_model=list[CandidateResultResponse])
def rank(job_description: str = Form(...), files: list[UploadFile] = File(...)):
    job = analyze_job_description(job_description)

    tmp_dir = Path(tempfile.mkdtemp())
    file_paths = []
    for f in files:
        path = tmp_dir / f.filename
        with path.open("wb") as buffer:
            shutil.copyfileobj(f.file, buffer)
        file_paths.append(path)

    results = rank_candidates(file_paths, job)

    return [
        CandidateResultResponse(
            filename=r.filename,
            name=r.name,
            email=r.email,
            phone=r.phone,
            matched_skills=r.matched_skills,
            missing_skills=r.missing_skills,
            score=ScoreBreakdownResponse(**r.score.model_dump()),
        )
        for r in results
    ]
