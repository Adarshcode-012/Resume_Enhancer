"""Resume generation and download router."""

import logging
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.generate import FinalResumeData, GeneratedResume
from app.services.resume_builder import ResumeBuilder
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["generate"])
logger = logging.getLogger("polishcv.generate")


@router.post("/generate", response_model=GeneratedResume)
async def generate_document(request: FinalResumeData) -> GeneratedResume:
    """
    Generate resume in DOCX and optionally PDF format.

    Request body includes:
        - contact, objective, education, skills, projects, experience, etc.
        - template_choice: "builtin:classic_pro" or "custom:{uuid}"
        - accent_color: Hex color like "#1F2937"

    Returns:
        GeneratedResume with file IDs
    """
    try:
        builder = ResumeBuilder()
        result = await builder.build(
            final_data=request,
            template_choice=request.template_choice,
            accent_color=request.accent_color,
        )
        return result
    except ValueError as e:
        logger.error(f"Invalid request: {e}")
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error(f"Generation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate resume") from e


@router.get("/download/{file_id}")
async def download_file(file_id: str, format: str = "docx"):
    """
    Download a generated resume file.

    Args:
        file_id: UUID of the file to download
        format: "docx" or "pdf"

    Returns:
        File as attachment

    Raises:
        404: If file not found or invalid UUID
        400: If invalid format
    """
    # Validate format
    if format not in ("docx", "pdf"):
        raise HTTPException(status_code=400, detail="Invalid format")

    # Validate UUID to prevent path traversal
    try:
        uuid.UUID(file_id)
    except (ValueError, AttributeError):
        raise HTTPException(status_code=400, detail="Invalid file ID") from None

    settings = get_settings()
    file_path = settings.temp_path / f"{file_id}.{format}"

    # Verify file exists and is in temp directory
    if not file_path.exists():
        logger.warning(f"File not found: {file_path}")
        raise HTTPException(
            status_code=404, 
            detail="File not found. It may have been deleted or the generation may have failed."
        )

    # Verify file is in temp dir (prevent path traversal)
    try:
        file_path.resolve().relative_to(settings.temp_path.resolve())
    except ValueError:
        logger.error(f"Path traversal attempt: {file_path}")
        raise HTTPException(status_code=400, detail="Invalid file path") from None

    content_type = (
        "application/pdf"
        if format == "pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    filename = f"PolishCV_Resume.{format}"

    try:
        # Read file into memory
        with open(file_path, "rb") as f:
            file_content = f.read()
        
        logger.info(f"Read file into memory: {file_path} ({len(file_content)} bytes)")
        
        # Delete file immediately after reading
        try:
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to delete file {file_path}: {e}")
        
        # Return as streaming response
        return StreamingResponse(
            iter([file_content]),
            media_type=content_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except FileNotFoundError as e:
        logger.error(f"File disappeared while reading: {file_path}")
        raise HTTPException(status_code=404, detail="File was deleted before download could complete") from e
    except Exception as e:
        logger.error(f"Error downloading file {file_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to download file") from e
