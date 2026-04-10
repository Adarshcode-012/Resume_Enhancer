"""LaTeX resume generation router."""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from app.services.latex_builder import build_latex

logger = logging.getLogger("polishcv.latex")
router = APIRouter(prefix="/api", tags=["latex"])


class ContactData(BaseModel):
    full_name: str = ""
    email: str = ""
    phone: str = ""
    linkedin_url: str = ""
    github_url: str = ""
    location: str = ""


class EducationData(BaseModel):
    school: str = ""
    institution: str = ""
    degree: str = ""
    year: str = ""
    year_range: str = ""
    cgpa_or_percentage: str = ""


class ExperienceData(BaseModel):
    job_title: str = ""
    role: str = ""
    company: str = ""
    dates: str = ""
    duration: str = ""
    technologies: str = ""
    tech_stack: str = ""
    location: str = ""
    bullets: List[str] = []
    description: str = ""


class ProjectData(BaseModel):
    name: str = ""
    title: str = ""
    technologies: str = ""
    tech_stack: str = ""
    github_url: str = ""
    description: str = ""


class LatexRequest(BaseModel):
    contact: ContactData
    objective: str = ""
    education: List[EducationData] = []
    skills: str = ""
    experience: List[ExperienceData] = []
    projects: List[ProjectData] = []
    achievements: List[str] = []
    certifications: List[str] = []


class LatexResponse(BaseModel):
    latex: str


@router.post("/generate-latex", response_model=LatexResponse)
async def generate_latex(request: LatexRequest) -> LatexResponse:
    """
    Convert enhanced resume data into a complete LaTeX document.
    Returns the raw LaTeX source as a string.
    """
    try:
        data = request.model_dump()
        latex_str = build_latex(data)
        return LatexResponse(latex=latex_str)
    except Exception as e:
        logger.error(f"LaTeX generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to generate LaTeX document."
        )
