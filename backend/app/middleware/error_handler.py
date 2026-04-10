"""Global exception handler middleware — catches unhandled errors and returns safe responses."""

import logging
import traceback

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

logger = logging.getLogger("polishcv")


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Catch any unhandled exception, log it, and return a generic 500."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        try:
            return await call_next(request)
        except Exception:
            logger.error(
                "Unhandled exception on %s %s:\n%s",
                request.method,
                request.url.path,
                traceback.format_exc(),
            )
            return JSONResponse(
                status_code=500,
                content={"detail": "An internal error occurred. Please try again later."},
            )
