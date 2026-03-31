"""Redis async client setup."""

import redis.asyncio as aioredis

from src.config import get_settings


def get_redis_client() -> aioredis.Redis:
    """Create an async Redis client with connection pooling."""
    settings = get_settings()
    return aioredis.from_url(settings.redis_url, decode_responses=True)
