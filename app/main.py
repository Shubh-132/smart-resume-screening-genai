"""
FastAPI application entry point (Phase 16).

Run with: uvicorn app.main:app --reload
API docs available at: http://localhost:8000/docs

Note: the Streamlit dashboard (frontend/streamlit_app.py) calls the service
layer directly rather than through this API, so both can be used
independently — this API exists to allow a non-Streamlit frontend (or
external system) to integrate with the same pipeline.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import job_routes, resume_routes, candidate_routes, interview_routes
from app.models.api_schemas import HealthResponse
from app.database.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Smart Resume Screening & Candidate Ranking API",
    description="AI-powered resume screening using semantic matching, weighted scoring, and explainable candidate analysis.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(job_routes.router)
app.include_router(resume_routes.router)
app.include_router(candidate_routes.router)
app.include_router(interview_routes.router)


@app.get("/api/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok", version="1.0.0")
