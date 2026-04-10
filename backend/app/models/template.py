"""Pydantic schemas for template management."""

from pydantic import BaseModel


class TemplateInfo(BaseModel):
    """Information about a template."""

    template_id: str
    name: str
    type: str  # "builtin" or "custom"
    description: str = ""


class TemplateUploadResponse(BaseModel):
    """Response after successful template upload."""

    template_id: str
    name: str
    message: str = "Template uploaded successfully"
    template_mode: str = "smart"  # "tokenized" or "smart"
    detected_sections: list[str] = []
    confidence: float = 0.0


class BuiltinTemplate(BaseModel):
    """Built-in template metadata."""

    id: str
    name: str
    filename: str
    description: str
