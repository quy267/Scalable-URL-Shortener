"""API middleware: rate limiting and global error handling."""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    DomainError,
    DuplicateEmailError,
    DuplicateShortCodeError,
    InvalidCredentialsError,
    UnauthorizedError,
    URLExpiredError,
    URLNotFoundError,
    UserNotFoundError,
)
from src.infrastructure.cache.redis_cache_service import RedisCacheService

# Map domain exceptions to HTTP status codes
EXCEPTION_STATUS_MAP = {
    URLNotFoundError: status.HTTP_404_NOT_FOUND,
    URLExpiredError: status.HTTP_410_GONE,
    DuplicateShortCodeError: status.HTTP_409_CONFLICT,
    DuplicateEmailError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    UserNotFoundError: status.HTTP_404_NOT_FOUND,
    UnauthorizedError: status.HTTP_403_FORBIDDEN,
}


def setup_middleware(app: FastAPI) -> None:
    """Configure all middleware on the FastAPI app."""

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global domain exception handler
    @app.exception_handler(DomainError)
    async def domain_exception_handler(request: Request, exc: DomainError):
        status_code = EXCEPTION_STATUS_MAP.get(type(exc), status.HTTP_400_BAD_REQUEST)
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})

    # Rate limiting middleware
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        # Skip rate limiting if Redis not available or for health endpoint
        if request.url.path == "/health":
            return await call_next(request)

        try:
            settings = request.app.state.settings
            cache = RedisCacheService(request.app.state.redis)
            client_ip = request.client.host if request.client else "unknown"
            allowed = await cache.check_rate_limit(
                client_ip,
                max_requests=settings.rate_limit_requests,
                window_seconds=settings.rate_limit_window_seconds,
            )
            if not allowed:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={"detail": "Rate limit exceeded"},
                    headers={"Retry-After": str(settings.rate_limit_window_seconds)},
                )
        except Exception:
            pass  # Don't block requests if rate limiting fails

        return await call_next(request)
