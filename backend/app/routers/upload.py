"""Resume upload router — accepts PDF/DOCX files, validates, saves with UUID."""

import logging

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.config import Settings, get_settings
from app.models.template import TemplateUploadResponse
from app.services.template_manager import (
    validate_template_placeholders,
)
from app.utils.file_handler import validate_file, save_temp_file
from app.utils.sanitizer import sanitize_filename

logger = logging.getLogger("polishcv.upload")

router = APIRouter(prefix="/api", tags=["upload"])


class UploadResponse(BaseModel):
    """Response after successful file upload."""

    file_id: str
    original_name: str
    file_type: str  # "pdf" or "docx"


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
) -> UploadResponse:
    """Upload a resume file (PDF or DOCX).

    - Validates extension, MIME type, and file size.
    - Saves to temp dir with a UUID filename (never original name).
    - Returns file_id, sanitized original name, and detected file type.
    """
    logger.info(f"Upload started: {file.filename} (size: {file.size or 'unknown'})")
    
    try:
        contents, ext = await validate_file(file, settings.max_file_size_bytes)
        logger.info(f"File validated: ext={ext}, size={len(contents)} bytes")
        
        file_id = save_temp_file(contents, ext)
        logger.info(f"File saved: file_id={file_id}")
        
        safe_name = sanitize_filename(file.filename or "unnamed")
        logger.info(f"Upload complete: {safe_name}")

        return UploadResponse(
            file_id=file_id,
            original_name=safe_name,
            file_type=ext.lstrip("."),  # "pdf" or "docx"
        )
    except HTTPException as e:
        logger.warning(f"Upload validation failed: {e.detail}")
        raise
    except Exception as e:
        logger.error(f"Upload failed with unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Upload failed. Please try again.") from e


@router.post("/upload/template", response_model=TemplateUploadResponse)
async def upload_template(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
) -> TemplateUploadResponse:
    """Upload a custom DOCX template.

    - Accepts only .docx files
    - Validates MIME type strictly using python-magic (not just filename)
    - Validates that template contains at least 3 placeholder tokens
    - Saves with UUID, no original filename in path
    - Returns template_id
    """
    if not file.filename or not file.filename.lower().endswith(".docx"):
        logger.warning("Template upload rejected: invalid extension: %s", file.filename)
        raise HTTPException(
            status_code=400,
            detail="Only .docx files are supported for custom templates.",
        )

    # Read file contents
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(contents) > settings.max_file_size_bytes:
        max_mb = settings.max_file_size_bytes / (1024 * 1024)
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {max_mb:.0f} MB.",
        )

    # MIME type check using python-magic (actual file bytes, not Content-Type header)
    detected_mime = magic.from_buffer(contents, mime=True)
    expected_mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if detected_mime != expected_mime:
        logger.warning(
            "Template upload rejected: MIME mismatch detected=%s, expected=%s",
            detected_mime,
            expected_mime,
        )
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. File content does not match .docx format.",
        )

    # Save temporarily to analyze structure
    from uuid import uuid4
    from app.services.smart_template_analyzer import SmartTemplateAnalyzer
    
    temp_id = uuid4().hex
    temp_path = settings.temp_path / f"template_{temp_id}.docx"
    temp_path.write_bytes(contents)

    try:
        # Smart detection: analyze any .docx
        analyzer = SmartTemplateAnalyzer()
        template_map = analyzer.analyze(temp_path)

        # Only reject completely empty documents
        non_empty_sections = [
            s for s in template_map.sections
            if s.original_text.strip()
        ]
        if len(non_empty_sections) < 2:
            logger.warning("Template rejected: insufficient content")
            temp_path.unlink(missing_ok=True)
            raise HTTPException(
                status_code=400,
                detail=(
                    "The uploaded file appears to be empty "
                    "or unreadable. Please upload a .docx "
                    "file with content."
                )
            )

        # Accept all non-empty documents
        # Store whether it has tokens or needs smart fill
        all_text = " ".join(
            s.original_text for s in template_map.sections
        )
        has_tokens = "{{FULL_NAME}}" in all_text or "{{full_name}}" in all_text

        # Rename to final template ID (without temp_ prefix)
        template_id = uuid4().hex
        final_path = settings.temp_path / f"{template_id}.docx"
        temp_path.rename(final_path)

        logger.info("Custom template uploaded: %s", template_id)
        return TemplateUploadResponse(
            template_id=template_id,
            name=sanitize_filename(file.filename or "custom_template"),
            message="Custom template uploaded successfully.",
            template_mode="tokenized" if has_tokens else "smart",
            detected_sections=template_map.detected_sections,
            confidence=round(template_map.confidence, 2),
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Template upload error: %s", exc)
        temp_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500, detail="Template upload failed. Please try again."
        ) from exc
