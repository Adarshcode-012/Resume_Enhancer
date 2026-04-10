"""Resume extraction router — parses uploaded file into structured data."""

import logging

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from app.models.resume import ResumeData
from app.config import Settings, get_settings

logger = logging.getLogger("polishcv.extract")

router = APIRouter(prefix="/api", tags=["extract"])


class ExtractRequest(BaseModel):
    """Request body for extraction."""

    file_id: str = Field(..., min_length=1, max_length=64)
    file_type: str = Field(..., pattern=r"^(pdf|docx)$")


@router.post("/extract", response_model=ResumeData)
async def extract_resume(
    request: ExtractRequest,
    settings: Settings = Depends(get_settings)
) -> ResumeData:
    """Parse an uploaded resume file into structured ResumeData.

    Uses hybrid advanced parser (AI-enriched) by default.
    Falls back to rule-based parser on AI errors.
    Temp file is always deleted after parsing.
    """
    
    try:
        if settings.USE_ADVANCED_PARSER:
            logger.info("Using advanced hybrid parser (AI-enriched)")
            from app.services.advanced_parser import AdvancedResumeParser
            parser = AdvancedResumeParser()
        else:
            logger.info("Using rule-based parser")
            from app.services.parser import ResumeParser
            parser = ResumeParser()

        data = await parser.parse(request.file_id, request.file_type)
        return data
    except ValueError as exc:
        logger.warning("Extraction error: %s", exc)
        raise HTTPException(
            status_code=400,
            detail="Could not extract data from the file. Please check the file and try again.",
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Unexpected extraction error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Extraction failed. Please try again.",
        ) from exc
