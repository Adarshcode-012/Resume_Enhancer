"""Pydantic schemas for ATS (Applicant Tracking System) matching."""

from typing import Literal

from pydantic import BaseModel, Field

from app.models.resume import EnhancedResumeData


class KeywordResult(BaseModel):
    """Result for a single keyword match."""

    keyword: str
    status: Literal["found", "missing"]
    found_in_section: str = ""  # e.g. "Skills", "Projects", "Experience"


class ATSResult(BaseModel):
    """Complete ATS matching result."""

    score: int | None  # 0–100, or None if no JD provided
    total_keywords: int
    found_count: int
    missing_count: int
    keywords: list[KeywordResult] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class ATSRequest(BaseModel):
    """Request body for ATS matching."""

    enhanced_resume: EnhancedResumeData
    job_description: str = Field(..., max_length=5000)
