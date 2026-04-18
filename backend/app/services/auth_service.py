"""JWT auth helpers — token creation, verification, password hashing."""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    return _pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd_context.verify(plain, hashed)


def create_access_token(user_id: str, secret: str, algorithm: str, expire_minutes: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)
    return jwt.encode({"sub": user_id, "exp": expire}, secret, algorithm=algorithm)


def decode_token(token: str, secret: str, algorithm: str) -> str:
    """Return user_id (sub claim) or raise ValueError."""
    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        user_id: str | None = payload.get("sub")
        if not user_id:
            raise ValueError("Invalid token payload")
        return user_id
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc
