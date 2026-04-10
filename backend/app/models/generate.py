"""Data models for resume generation."""

from typing import Optional, List
from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    """Contact information."""

    full_name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=5)
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None


class EducationEntry(BaseModel):
    """Education entry."""

    degree: str
    school: str
    year: Optional[str] = None


class ProjectEntry(BaseModel):
    """Project entry."""

    name: str
    technologies: Optional[str] = None
    description: str


class ExperienceEntry(BaseModel):
    """Experience entry."""

    job_title: str
    company: str
    dates: str
    bullets: List[str] = Field(default_factory=list)


class FinalResumeData(BaseModel):
    """Complete resume data ready for generation."""

    contact: ContactInfo
    objective: str
    education: List[EducationEntry] = Field(default_factory=list)
    skills: str = ""
    projects: List[ProjectEntry] = Field(default_factory=list)
    experience: List[ExperienceEntry] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    accent_color: str = "#1D9E75"
    template_choice: str = Field(..., description="Template ID: 'builtin:name' or 'custom:uuid'")


class GeneratedResume(BaseModel):
    """Generated resume output."""

    docx_id: str = Field(..., description="UUID of generated DOCX file")
    pdf_id: Optional[str] = Field(None, description="UUID of generated PDF (None if custom template)")
    pdf_available: bool = Field(..., description="Whether PDF export is available")
