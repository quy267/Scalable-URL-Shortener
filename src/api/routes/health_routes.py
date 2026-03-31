"""Health check endpoint."""

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(request: Request):
    """Check MongoDB and Redis connectivity."""
    checks = {"status": "healthy", "mongodb": "ok", "redis": "ok"}

    try:
        await request.app.state.db.command("ping")
    except Exception:
        checks["mongodb"] = "error"
        checks["status"] = "unhealthy"

    try:
        await request.app.state.redis.ping()
    except Exception:
        checks["redis"] = "error"
        checks["status"] = "unhealthy"

    return checks
