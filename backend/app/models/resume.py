"""Pydantic schemas for structured resume data."""

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------

class AIEnhancementError(Exception):
    """Raised when the AI enhancement fails."""

    def __init__(self, message: str = "AI enhancement failed."):
        self.message = message
        super().__init__(self.message)


# ---------------------------------------------------------------------------
# Resume Structure
# ---------------------------------------------------------------------------

class ContactInfo(BaseModel):
    full_name: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    portfolio: str = ""


class EducationEntry(BaseModel):
    institution: str = ""
    degree: str = ""
    cgpa_or_percentage: str = ""
    year_range: str = ""


class ProjectEntry(BaseModel):
    title: str = ""
    description: str = ""
    tech_stack: str = ""


class ExperienceEntry(BaseModel):
    company: str = ""
    role: str = ""
    duration: str = ""
    description: str = ""
    tech_stack: str = ""


class ResumeData(BaseModel):
    """Full structured resume — every field has a safe default."""

    contact: ContactInfo = Field(default_factory=ContactInfo)
    objective: str = ""
    education: list[EducationEntry] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    publications: list[str] = Field(default_factory=list)
    extracurricular: list[str] = Field(default_factory=list)
    positions_of_responsibility: list[str] = Field(default_factory=list)
    raw_text: str = ""
    domain: str = "general"
    missing_sections: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# AI Enhancement
# ---------------------------------------------------------------------------

class EnhancedResumeData(BaseModel):
    """Response from AI enhancement — only the rewritten fields."""

    objective: str = ""
    skills_formatted: str = ""
    projects: list[ProjectEntry] = Field(default_factory=list)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class EnhanceRequest(BaseModel):
    """Request body for POST /api/enhance."""

    resume_data: ResumeData
    domain: str = Field(default="general", max_length=50)


class EnhanceResponse(BaseModel):
    """Full response from the enhance endpoint."""

    enhanced: EnhancedResumeData
    original: ResumeData
    suggestions: list[str] = Field(default_factory=list)
