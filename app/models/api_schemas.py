"""
Pydantic request/response models for the FastAPI layer (Phase 16).
Kept separate from the internal service models so the API contract can
evolve independently of internal implementation details.
"""

from __future__ import annotations

from pydantic import BaseModel


class JobAnalyzeRequest(BaseModel):
    text: str


class JobAnalyzeResponse(BaseModel):
    title: str
    required_skills: list[str]
    preferred_skills: list[str]
    min_experience_years: float | None
    education_requirement: str


class ScoreBreakdownResponse(BaseModel):
    skills: float
    semantic: float
    experience: float
    projects: float
    education: float
    certifications: float
    responsibilities: float
    final_score: float
    recommendation: str


class CandidateResultResponse(BaseModel):
    filename: str
    name: str
    email: str
    phone: str
    matched_skills: list[str]
    missing_skills: list[str]
    score: ScoreBreakdownResponse


class HealthResponse(BaseModel):
    status: str
    version: str
