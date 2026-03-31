"""Redis cache service for URL caching, counters, rate limiting, and token storage."""

import time

import redis.asyncio as aioredis


class RedisCacheService:
    """Redis-backed cache for URL lookups, counters, rate limiting, and auth tokens."""

    def __init__(self, redis_client: aioredis.Redis):
        self._redis = redis_client

    # --- URL cache ---

    async def cache_url(self, short_code: str, long_url: str, ttl: int = 3600) -> None:
        """Cache a short_code → long_url mapping with TTL in seconds."""
        await self._redis.set(f"url:{short_code}", long_url, ex=ttl)

    async def get_cached_url(self, short_code: str) -> str | None:
        """Get cached long_url for short_code. Returns None on miss."""
        return await self._redis.get(f"url:{short_code}")

    async def invalidate_url(self, short_code: str) -> None:
        """Remove a cached URL entry."""
        await self._redis.delete(f"url:{short_code}")

    # --- Counter ---

    async def increment_counter(self) -> int:
        """Atomically increment and return the global URL counter."""
        return await self._redis.incr("url:counter")

    # --- Rate limiting (sliding window) ---

    async def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """Check if key is within rate limit. Returns True if allowed, False if exceeded."""
        now = time.time()
        pipe = self._redis.pipeline()
        redis_key = f"rate:{key}"

        # Remove old entries outside the window
        pipe.zremrangebyscore(redis_key, 0, now - window_seconds)
        # Add current request
        pipe.zadd(redis_key, {str(now): now})
        # Count requests in window
        pipe.zcard(redis_key)
        # Set expiry on the key
        pipe.expire(redis_key, window_seconds)

        results = await pipe.execute()
        request_count = results[2]
        return request_count <= max_requests

    # --- Refresh tokens ---

    async def store_refresh_token(self, user_id: str, token: str, ttl: int) -> None:
        """Store a refresh token for a user with TTL in seconds."""
        await self._redis.set(f"refresh:{user_id}", token, ex=ttl)

    async def get_refresh_token(self, user_id: str) -> str | None:
        """Get stored refresh token for user."""
        return await self._redis.get(f"refresh:{user_id}")

    async def revoke_refresh_token(self, user_id: str) -> None:
        """Delete stored refresh token for user."""
        await self._redis.delete(f"refresh:{user_id}")
