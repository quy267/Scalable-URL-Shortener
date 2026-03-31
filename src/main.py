"""FastAPI application factory."""

from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from src.api.middleware import setup_middleware
from src.api.routes.analytics_routes import router as analytics_router
from src.api.routes.auth_routes import router as auth_router
from src.api.routes.health_routes import router as health_router
from src.api.routes.url_routes import router as url_router
from src.config import get_settings
from src.infrastructure.database.mongodb_client import create_indexes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app startup/shutdown: connect and disconnect MongoDB + Redis."""
    settings = get_settings()

    # Startup
    app.state.mongo_client = AsyncIOMotorClient(settings.mongo_uri)
    app.state.db = app.state.mongo_client[settings.mongo_db_name]
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    await create_indexes(app.state.db)

    yield

    # Shutdown
    await app.state.redis.close()
    app.state.mongo_client.close()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title="Scalable URL Shortener",
        version="0.1.0",
        description="High-scale URL shortener with analytics and auth",
        lifespan=lifespan,
    )
    app.state.settings = settings
    setup_middleware(app)
    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(url_router)
    app.include_router(analytics_router)
    return app


app = create_app()
