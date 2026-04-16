"""AI resume enhancement router with in-memory rate limiting."""

import logging
import time
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Request

from app.models.resume import (
    AIEnhancementError,
    EnhanceRequest,
    EnhanceResponse,
    TokenUsage,
)
from app.services.ai_enhancer import AIEnhancer

logger = logging.getLogger("polishcv.enhance")

router = APIRouter(prefix="/api", tags=["enhance"])

# ---------------------------------------------------------------------------
# Simple in-memory rate limiter: max 5 requests per IP per 60 seconds
# ---------------------------------------------------------------------------
_RATE_LIMIT = 5
_RATE_WINDOW = 60  # seconds

_request_log: dict[str, list[float]] = defaultdict(list)


def _check_rate_limit(client_ip: str) -> None:
    """Raise HTTP 429 if the IP has exceeded the rate limit."""
    now = time.time()
    # Prune old timestamps
    _request_log[client_ip] = [
        ts for ts in _request_log[client_ip] if now - ts < _RATE_WINDOW
    ]
    if len(_request_log[client_ip]) >= _RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute before trying again.",
        )
    _request_log[client_ip].append(now)


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------

@router.post("/enhance", response_model=EnhanceResponse)
async def enhance(request: EnhanceRequest, raw_request: Request) -> EnhanceResponse:
    """Send structured resume data to AI for enhancement.

    Rate limited: max 5 requests per IP per 60 seconds.
    """
    client_ip = raw_request.client.host if raw_request.client else "unknown"
    _check_rate_limit(client_ip)

    enhancer = AIEnhancer()

    try:
        enhanced, token_usage = await enhancer.enhance(request.resume_data, request.domain)
        return EnhanceResponse(
            enhanced=enhanced,
            original=request.resume_data,
            suggestions=[],
            token_usage=token_usage,
        )
    except AIEnhancementError as exc:
        logger.warning("Enhancement error: %s", exc.message)
        raise HTTPException(status_code=502, detail=exc.message) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Unexpected enhancement error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Enhancement failed. Please try again.",
        ) from exc
