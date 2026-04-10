"""ATS keyword matching router."""

import logging
import re

from fastapi import APIRouter, HTTPException

from app.models.ats import ATSRequest, ATSResult
from app.services.ats_matcher import ATSMatcher

logger = logging.getLogger("polishcv.ats")

router = APIRouter(prefix="/api", tags=["ats"])


def _sanitize_jd(text: str) -> str:
    """Sanitize job description: strip HTML, null bytes, excess whitespace."""
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Remove null bytes
    text = text.replace("\x00", "")
    # Collapse whitespace
    text = " ".join(text.split())
    return text.strip()


@router.post("/ats", response_model=ATSResult)
async def ats_match(request: ATSRequest) -> ATSResult:
    """Match enhanced resume against job description keywords.
    
    - Validates JD length (50-5000 chars)
    - Sanitizes JD (HTML stripped, null bytes removed)
    - All matching is local (no AI API calls)
    - Returns ATS score 0-100, keyword matches, and suggestions
    """
    # Validate and sanitize JD
    jd = _sanitize_jd(request.job_description)
    
    if len(jd) < 50:
        logger.warning("JD too short: %d chars", len(jd))
        raise HTTPException(
            status_code=400,
            detail="Job description must be at least 50 characters."
        )
    
    if len(jd) > 5000:
        logger.warning("JD too long: %d chars", len(jd))
        raise HTTPException(
            status_code=400,
            detail="Job description must not exceed 5000 characters."
        )
    
    try:
        matcher = ATSMatcher()
        result = await matcher.match(request.enhanced_resume, jd)
        logger.info("ATS match completed: score=%s", result.score)
        return result
    except Exception as exc:
        logger.error("ATS matching error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="ATS matching failed. Please try again."
        ) from exc

