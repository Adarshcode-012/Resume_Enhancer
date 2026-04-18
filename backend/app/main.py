"""FastAPI application factory — CORS, middleware, and router registration."""

import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.middleware.error_handler import ErrorHandlerMiddleware
from app.routers import upload, extract, enhance, ats, generate, templates, latex, latex_compile, readme, portfolio, linkedin_review, auth, admin, leaderboard

# ---------------------------------------------------------------------------
# Cached settings accessor (used as a FastAPI dependency)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _cached_settings() -> Settings:
    return get_settings()

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
_settings = _cached_settings()
_log_level = getattr(
    logging,
    _settings.LOG_LEVEL.upper(),
    logging.INFO,
)
logging.basicConfig(
    level=_log_level,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("polishcv")


# ---------------------------------------------------------------------------
# Background cleanup task — removes orphaned temp files older than 30 minutes
# ---------------------------------------------------------------------------
async def cleanup_old_temp_files() -> None:
    """Continuously clean up temp files older than 30 minutes."""
    logger.info("Temp file cleanup task started")
    while True:
        try:
            await asyncio.sleep(600)  # Run every 10 minutes
            now = time.time()
            settings = _cached_settings()
            temp_dir = settings.temp_path
            
            if not temp_dir.exists():
                continue
                
            deleted_count = 0
            for fname in os.listdir(temp_dir):
                if fname == '.gitkeep':
                    continue
                    
                fpath = os.path.join(temp_dir, fname)
                if os.path.isfile(fpath):
                    age_seconds = now - os.path.getmtime(fpath)
                    if age_seconds > 1800:  # 30 minutes
                        try:
                            os.remove(fpath)
                            deleted_count += 1
                            logger.debug(f"Cleaned up old temp file: {fname}")
                        except Exception as e:
                            logger.warning(f"Failed to delete temp file {fname}: {e}")
            
            if deleted_count > 0:
                logger.info(f"Cleanup task removed {deleted_count} orphaned temp files")
        except Exception as e:
            logger.error(f"Error in cleanup task: {e}")


# ---------------------------------------------------------------------------
# Lifespan — startup / shutdown logic
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    settings = _cached_settings()
    settings.temp_path  # ensure temp dir exists on startup
    
    # Initialize built-in templates
    from app.services.template_manager import create_builtin_templates
    create_builtin_templates()
    
    # Start background cleanup task
    cleanup_task = asyncio.create_task(cleanup_old_temp_files())
    
    logger.info("PolishCV backend started (origin=%s)", settings.ALLOWED_ORIGIN)
    yield
    
    # Cleanup on shutdown
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        logger.info("Cleanup task cancelled on shutdown")
    
    from app.database import close_client
    await close_client()
    logger.info("PolishCV backend shutting down")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
_cfg = _cached_settings()
app = FastAPI(
    title="PolishCV API",
    version="1.0.0",
    docs_url="/docs" if _cfg.DEBUG else None,
    redoc_url="/redoc" if _cfg.DEBUG else None,
    openapi_url="/openapi.json" if _cfg.DEBUG else None,
    lifespan=lifespan,
)

# -- Middleware (order matters: last added = outermost) ----------------------
# CORS MUST be outermost to handle preflight requests
_origins = [
    o.strip()
    for o in _cfg.ALLOWED_ORIGIN.split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

# Security headers
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest
from starlette.responses import Response as StarletteResponse

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: StarletteRequest,
        call_next,
    ) -> StarletteResponse:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = (
            "strict-origin-when-cross-origin"
        )
        return response

app.add_middleware(SecurityHeadersMiddleware)

# Error handling is second layer
app.add_middleware(ErrorHandlerMiddleware)

# -- Routers ----------------------------------------------------------------
app.include_router(upload.router)
app.include_router(extract.router)
app.include_router(enhance.router)
app.include_router(ats.router)
app.include_router(templates.router)
app.include_router(generate.router)
app.include_router(latex.router)
app.include_router(latex_compile.router)
app.include_router(readme.router)
app.include_router(portfolio.router)
app.include_router(linkedin_review.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(leaderboard.router)


# -- Health check -----------------------------------------------------------
@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Liveness probe — returns 200 with status ok."""
    return {"status": "ok"}
