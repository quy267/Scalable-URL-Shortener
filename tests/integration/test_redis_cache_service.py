"""Integration tests for RedisCacheService."""

import pytest

from src.infrastructure.cache.redis_cache_service import RedisCacheService


@pytest.fixture
def cache_service(redis_client):
    return RedisCacheService(redis_client)


class TestRedisCacheURL:
    async def test_cache_and_get_url(self, cache_service):
        await cache_service.cache_url("abc123", "https://example.com")
        result = await cache_service.get_cached_url("abc123")
        assert result == "https://example.com"

    async def test_get_missing_url_returns_none(self, cache_service):
        result = await cache_service.get_cached_url("nonexistent")
        assert result is None

    async def test_invalidate_url(self, cache_service):
        await cache_service.cache_url("inv123", "https://example.com")
        await cache_service.invalidate_url("inv123")
        result = await cache_service.get_cached_url("inv123")
        assert result is None


class TestRedisCounter:
    async def test_increment_counter_sequential(self, cache_service):
        val1 = await cache_service.increment_counter()
        val2 = await cache_service.increment_counter()
        val3 = await cache_service.increment_counter()
        assert val2 == val1 + 1
        assert val3 == val2 + 1


class TestRedisRateLimiting:
    async def test_rate_limit_allows_within_limit(self, cache_service):
        allowed = await cache_service.check_rate_limit("test-ip", max_requests=5, window_seconds=60)
        assert allowed is True

    async def test_rate_limit_blocks_over_limit(self, cache_service):
        for _ in range(5):
            await cache_service.check_rate_limit("blocked-ip", max_requests=5, window_seconds=60)
        blocked = await cache_service.check_rate_limit("blocked-ip", max_requests=5, window_seconds=60)
        assert blocked is False


class TestRedisRefreshTokens:
    async def test_store_and_get_refresh_token(self, cache_service):
        await cache_service.store_refresh_token("user1", "token123", ttl=3600)
        result = await cache_service.get_refresh_token("user1")
        assert result == "token123"

    async def test_get_missing_token_returns_none(self, cache_service):
        result = await cache_service.get_refresh_token("nobody")
        assert result is None

    async def test_revoke_refresh_token(self, cache_service):
        await cache_service.store_refresh_token("user2", "token456", ttl=3600)
        await cache_service.revoke_refresh_token("user2")
        result = await cache_service.get_refresh_token("user2")
        assert result is None
