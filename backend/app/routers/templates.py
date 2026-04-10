"""Template management router."""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.models.template import BuiltinTemplate
from app.services.template_manager import BUILTIN_TEMPLATES

logger = logging.getLogger("polishcv.templates")

router = APIRouter(prefix="/api", tags=["templates"])


@router.get("/templates/builtin", response_model=list[BuiltinTemplate])
async def list_builtin_templates() -> list[BuiltinTemplate]:
    """List all built-in templates."""
    return [
        BuiltinTemplate(
            id=template_id,
            name=info["name"],
            filename=info["filename"],
            description=info["description"],
        )
        for template_id, info in BUILTIN_TEMPLATES.items()
    ]


@router.get("/templates/sample-download")
async def download_sample_template():
    """Serve the sample tokenized template for users to download and customize."""
    sample_path = Path(__file__).parent.parent.parent / "templates" / "docx" / "sample_template.docx"
    
    if not sample_path.exists():
        logger.error(f"Sample template not found: {sample_path}")
        raise HTTPException(
            status_code=404,
            detail="Sample template not found. Please contact support.",
        )
    
    return FileResponse(
        path=str(sample_path),
        media_type=(
            "application/vnd.openxmlformats-officedocument"
            ".wordprocessingml.document"
        ),
        filename="PolishCV_Sample_Template.docx",
        headers={
            "Content-Disposition": "attachment; filename=PolishCV_Sample_Template.docx"
        },
    )
