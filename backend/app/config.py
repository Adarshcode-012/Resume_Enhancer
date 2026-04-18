"""Application settings loaded from environment variables via pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration — every value comes from .env or environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    OPENAI_API_KEY: str
    MONGODB_URL: str = ""
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440  # 24 hours
    ALLOWED_ORIGIN: str = "http://localhost:5173"
    MAX_FILE_SIZE_MB: int = 5
    TEMP_DIR: str = "./temp"
    LOG_LEVEL: str = "INFO"
    DEBUG: bool = False
    USE_ADVANCED_PARSER: bool = True

    @property
    def max_file_size_bytes(self) -> int:
        """Return max upload size in bytes."""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @property
    def temp_path(self) -> Path:
        """Return resolved (absolute) temp directory path, creating it if needed."""
        path = Path(self.TEMP_DIR).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached factory — creates one Settings instance for the process lifetime."""
    return Settings()

