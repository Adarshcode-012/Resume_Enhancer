"""Auth router — POST /api/auth/login, GET /api/auth/me"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from app.config import get_settings
from app.database import get_db
from app.services.auth_service import verify_password, create_access_token, decode_token

router = APIRouter(prefix="/api/auth", tags=["auth"])
_bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    token: str
    email: str
    is_admin: bool


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    """FastAPI dependency — returns user doc or raises 401."""
    settings = get_settings()
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        user_id = decode_token(
            credentials.credentials,
            settings.JWT_SECRET,
            settings.JWT_ALGORITHM,
        )
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))

    db = get_db(settings.MONGODB_URL)
    from bson import ObjectId
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if not user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


@router.post("/login", response_model=LoginResponse)
async def login(body: LoginRequest) -> LoginResponse:
    settings = get_settings()
    db = get_db(settings.MONGODB_URL)

    user = await db.users.find_one({"email": body.email.lower().strip()})
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(
        str(user["_id"]),
        settings.JWT_SECRET,
        settings.JWT_ALGORITHM,
        settings.JWT_EXPIRE_MINUTES,
    )
    return LoginResponse(token=token, email=user["email"], is_admin=user.get("is_admin", False))


@router.get("/me")
async def me(user: dict = Depends(get_current_user)) -> dict:
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "is_admin": user.get("is_admin", False),
        "limits": user.get("limits", {}),
        "usage": user.get("usage", {}),
    }
