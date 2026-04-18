"""Admin router — student management and usage stats."""

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.config import get_settings
from app.database import get_db
from app.routers.auth import require_admin
from app.services.auth_service import hash_password

router = APIRouter(prefix="/api/admin", tags=["admin"])

_DEFAULT_LIMITS = {"resume": 50, "linkedin": 50, "readme": 50, "portfolio": 50}
_EMPTY_USAGE = {
    "resume":    {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
    "linkedin":  {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
    "readme":    {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
    "portfolio": {"count": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0},
}


class CreateUserRequest(BaseModel):
    email: str
    password: str
    is_admin: bool = False
    limits: dict | None = None


class UpdateLimitsRequest(BaseModel):
    limits: dict


def _serialize_user(u: dict) -> dict:
    usage = u.get("usage", {})
    resume_u = usage.get("resume", {})
    linkedin_u = usage.get("linkedin", {})
    readme_u = usage.get("readme", {})
    portfolio_u = usage.get("portfolio", {})

    total_cost = (
        resume_u.get("cost_usd", 0)
        + linkedin_u.get("cost_usd", 0)
        + readme_u.get("cost_usd", 0)
        + portfolio_u.get("cost_usd", 0)
    )

    return {
        "id": str(u["_id"]),
        "email": u["email"],
        "is_admin": u.get("is_admin", False),
        "limits": u.get("limits", _DEFAULT_LIMITS),
        "usage": usage,
        "total_cost_usd": round(total_cost, 6),
        "created_at": u.get("created_at", "").isoformat() if isinstance(u.get("created_at"), datetime) else "",
    }


@router.post("/users", status_code=201)
async def create_user(body: CreateUserRequest, _admin=Depends(require_admin)) -> dict:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)

    email = body.email.lower().strip()
    if await db.users.find_one({"email": email}):
        raise HTTPException(status_code=409, detail="Email already registered")

    doc = {
        "email": email,
        "password_hash": hash_password(body.password),
        "is_admin": body.is_admin,
        "limits": body.limits or _DEFAULT_LIMITS.copy(),
        "usage": {k: v.copy() for k, v in _EMPTY_USAGE.items()},
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.users.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize_user(doc)


@router.get("/users")
async def list_users(_admin=Depends(require_admin)) -> list:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    users = []
    async for u in db.users.find():
        users.append(_serialize_user(u))
    return users


@router.patch("/users/{user_id}/limits")
async def update_limits(
    user_id: str,
    body: UpdateLimitsRequest,
    _admin=Depends(require_admin),
) -> dict:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    result = await db.users.find_one_and_update(
        {"_id": ObjectId(user_id)},
        {"$set": {"limits": body.limits}},
        return_document=True,
    )
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return _serialize_user(result)


@router.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: str, _admin=Depends(require_admin)) -> None:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    await db.users.delete_one({"_id": ObjectId(user_id)})


@router.get("/stats")
async def global_stats(_admin=Depends(require_admin)) -> dict:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    total_users = await db.users.count_documents({"is_admin": False})
    totals: dict = {"resume": 0.0, "linkedin": 0.0, "readme": 0.0, "portfolio": 0.0, "all": 0.0}
    async for u in db.users.find({"is_admin": False}):
        for feature in ("resume", "linkedin", "readme", "portfolio"):
            cost = u.get("usage", {}).get(feature, {}).get("cost_usd", 0)
            totals[feature] += cost
            totals["all"] += cost
    for k in totals:
        totals[k] = round(totals[k], 6)
    return {"total_users": total_users, "total_cost_usd": totals}
