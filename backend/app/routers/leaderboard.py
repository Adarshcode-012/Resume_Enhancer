"""Leaderboard + evaluation router."""

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.config import get_settings
from app.database import get_db
from app.routers.auth import get_current_user, require_admin

router = APIRouter(prefix="/api/leaderboard", tags=["leaderboard"])

# Base weekly pay (monthly stipend / 4 weeks)
WEEK_BASE: dict[int, int] = {
    1: 750, 2: 750, 3: 750, 4: 750,
    5: 1250, 6: 1250, 7: 1250, 8: 1250,
    9: 1750, 10: 1750, 11: 1750, 12: 1750,
}

WEEK_MONTH: dict[int, int] = {
    **{w: 1 for w in range(1, 5)},
    **{w: 2 for w in range(5, 9)},
    **{w: 3 for w in range(9, 13)},
}

# Cash prizes for top-3 per month
MONTH_PRIZES = {1: [500, 300, 200], 2: [750, 500, 250], 3: [1000, 700, 300]}


class EvaluationUpsert(BaseModel):
    user_id: str
    week: int
    tasks_done: list[bool]
    brownie_bonus: int = 0
    manual_bonus: int = 0
    manual_note: str = ""


def _base_for_week(week: int, tasks_done: list[bool]) -> int:
    """Pro-rate base pay by fraction of tasks completed."""
    if not tasks_done:
        return 0
    frac = sum(tasks_done) / len(tasks_done)
    return round(WEEK_BASE.get(week, 0) * frac)


async def _build_leaderboard(db) -> list[dict]:
    """Aggregate all evaluations per non-admin user."""
    users: dict[str, dict] = {}
    async for u in db.users.find({"is_admin": False}):
        uid = str(u["_id"])
        users[uid] = {
            "id": uid,
            "email": u["email"],
            "weeks": {},
            "total_base": 0,
            "total_brownie": 0,
            "total_manual": 0,
            "total_earned": 0,
        }

    async for ev in db.evaluations.find():
        uid = str(ev["user_id"])
        if uid not in users:
            continue
        week = ev["week"]
        tasks_done = ev.get("tasks_done", [])
        base = _base_for_week(week, tasks_done)
        brownie = ev.get("brownie_bonus", 0)
        manual = ev.get("manual_bonus", 0)
        total_week = base + brownie + manual
        users[uid]["weeks"][week] = {
            "base": base,
            "brownie": brownie,
            "manual": manual,
            "total": total_week,
            "tasks_done": tasks_done,
            "manual_note": ev.get("manual_note", ""),
            "evaluated_at": ev.get("evaluated_at", ""),
        }
        users[uid]["total_base"] += base
        users[uid]["total_brownie"] += brownie
        users[uid]["total_manual"] += manual
        users[uid]["total_earned"] += total_week

    return sorted(users.values(), key=lambda x: x["total_earned"], reverse=True)


@router.get("")
async def get_leaderboard(_user=Depends(get_current_user)) -> list:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    board = await _build_leaderboard(db)

    # Assign global rank
    for i, entry in enumerate(board):
        entry["rank"] = i + 1

    # Assign per-month rank + prize
    for month in range(1, 4):
        month_weeks = [w for w, m in WEEK_MONTH.items() if m == month]
        month_entries = []
        for entry in board:
            month_total = sum(
                entry["weeks"].get(w, {}).get("total", 0) for w in month_weeks
            )
            month_entries.append((entry["id"], month_total))
        month_entries.sort(key=lambda x: x[1], reverse=True)
        prizes = MONTH_PRIZES.get(month, [])
        for rank, (uid, _) in enumerate(month_entries[:3], 1):
            for entry in board:
                if entry["id"] == uid:
                    entry.setdefault("month_prizes", {})[month] = {
                        "rank": rank,
                        "prize": prizes[rank - 1] if rank - 1 < len(prizes) else 0,
                    }

    return board


@router.get("/me")
async def my_stats(user=Depends(get_current_user)) -> dict:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    board = await _build_leaderboard(db)
    for i, entry in enumerate(board):
        entry["rank"] = i + 1
    uid = str(user["_id"])
    for entry in board:
        if entry["id"] == uid:
            return entry
    return {}


# ── Admin: upsert evaluation ──────────────────────────────────────────────────

@router.post("/evaluate")
async def upsert_evaluation(
    body: EvaluationUpsert,
    _admin=Depends(require_admin),
) -> dict:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)

    if body.week < 1 or body.week > 12:
        raise HTTPException(status_code=400, detail="Week must be 1–12")

    doc = {
        "user_id": ObjectId(body.user_id),
        "week": body.week,
        "tasks_done": body.tasks_done,
        "brownie_bonus": body.brownie_bonus,
        "manual_bonus": body.manual_bonus,
        "manual_note": body.manual_note,
        "evaluated_at": datetime.now(timezone.utc),
    }

    await db.evaluations.update_one(
        {"user_id": ObjectId(body.user_id), "week": body.week},
        {"$set": doc},
        upsert=True,
    )
    return {"ok": True}


@router.get("/evaluations/{user_id}")
async def get_user_evaluations(
    user_id: str,
    _admin=Depends(require_admin),
) -> list:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)
    evs = []
    async for ev in db.evaluations.find({"user_id": ObjectId(user_id)}):
        ev["_id"] = str(ev["_id"])
        ev["user_id"] = str(ev["user_id"])
        if isinstance(ev.get("evaluated_at"), datetime):
            ev["evaluated_at"] = ev["evaluated_at"].isoformat()
        evs.append(ev)
    return sorted(evs, key=lambda x: x["week"])
