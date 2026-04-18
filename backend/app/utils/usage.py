"""Helpers for checking and recording per-user feature usage."""

from bson import ObjectId
from fastapi import HTTPException

from app.database import get_db
from app.config import get_settings

_FEATURE_NAMES = {"resume", "linkedin", "readme", "portfolio"}


async def check_and_increment(user: dict, feature: str) -> None:
    """Raise 403 if limit reached; otherwise increment count in DB."""
    if feature not in _FEATURE_NAMES:
        return

    limits = user.get("limits", {})
    usage = user.get("usage", {})
    limit = limits.get(feature, 50)
    count = usage.get(feature, {}).get("count", 0)

    if count >= limit:
        raise HTTPException(
            status_code=403,
            detail=f"You have reached your {feature} limit ({limit}). Contact admin to increase it.",
        )

    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    await db.users.update_one(
        {"_id": ObjectId(str(user["_id"]))},
        {"$inc": {f"usage.{feature}.count": 1}},
    )


async def record_tokens(user: dict, feature: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None:
    """Accumulate token usage for a completed API call."""
    if feature not in _FEATURE_NAMES:
        return
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    await db.users.update_one(
        {"_id": ObjectId(str(user["_id"]))},
        {
            "$inc": {
                f"usage.{feature}.input_tokens": input_tokens,
                f"usage.{feature}.output_tokens": output_tokens,
                f"usage.{feature}.cost_usd": cost_usd,
            }
        },
    )
