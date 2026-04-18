"""AI resume enhancement router."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from app.models.resume import AIEnhancementError, EnhanceRequest, EnhanceResponse
from app.routers.auth import get_current_user
from app.services.ai_enhancer import AIEnhancer
from app.utils.usage import check_and_increment, record_tokens

logger = logging.getLogger("polishcv.enhance")

router = APIRouter(prefix="/api", tags=["enhance"])


@router.post("/enhance", response_model=EnhanceResponse)
async def enhance(
    request: EnhanceRequest,
    user: dict = Depends(get_current_user),
) -> EnhanceResponse:
    await check_and_increment(user, "resume")

    enhancer = AIEnhancer()
    try:
        enhanced, token_usage = await enhancer.enhance(request.resume_data, request.domain)
    except AIEnhancementError as exc:
        logger.warning("Enhancement error: %s", exc.message)
        raise HTTPException(status_code=502, detail=exc.message) from exc
    except Exception as exc:
        logger.error("Unexpected enhancement error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail="Enhancement failed. Please try again.") from exc

    await record_tokens(
        user, "resume",
        token_usage.input_tokens,
        token_usage.output_tokens,
        token_usage.cost_usd,
    )

    return EnhanceResponse(
        enhanced=enhanced,
        original=request.resume_data,
        suggestions=[],
        token_usage=token_usage,
    )
