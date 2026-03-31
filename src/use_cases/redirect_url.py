"""Redirect URL use case — the hot path."""

from src.domain.exceptions import URLExpiredError, URLNotFoundError
from src.domain.repositories.url_repository import URLRepository
from src.infrastructure.cache.redis_cache_service import RedisCacheService


class RedirectURL:
    """Handle URL redirect with cache-first lookup."""

    def __init__(self, url_repo: URLRepository, cache: RedisCacheService):
        self._url_repo = url_repo
        self._cache = cache

    async def execute(self, short_code: str) -> str:
        """Resolve short_code to long_url. Returns the long URL string."""
        # Cache-first lookup
        cached = await self._cache.get_cached_url(short_code)
        if cached:
            return cached

        # Cache miss — query MongoDB
        url = await self._url_repo.get_by_short_code(short_code)
        if url is None or not url.is_active:
            raise URLNotFoundError(f"URL '{short_code}' not found")

        if url.is_expired:
            raise URLExpiredError(f"URL '{short_code}' has expired")

        # Cache for next time
        await self._cache.cache_url(short_code, url.long_url)
        return url.long_url
