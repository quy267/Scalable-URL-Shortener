"""Create short URL use case."""

from src.domain.entities.url import URL
from src.domain.repositories.url_repository import URLRepository
from src.infrastructure.cache.redis_cache_service import RedisCacheService
from src.infrastructure.encoding.base62_encoder import encode


class CreateShortURL:
    """Handle URL shortening with auto-generated or custom short codes."""

    def __init__(self, url_repo: URLRepository, cache: RedisCacheService):
        self._url_repo = url_repo
        self._cache = cache

    async def execute(
        self,
        long_url: str,
        user_id: str,
        custom_alias: str | None = None,
        expires_in_hours: int | None = None,
    ) -> URL:
        """Create a shortened URL."""
        from datetime import datetime, timedelta, timezone

        expires_at = None
        if expires_in_hours:
            expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)

        if custom_alias:
            short_code = custom_alias
        else:
            counter = await self._cache.increment_counter()
            short_code = encode(counter)

        url = URL(
            long_url=long_url,
            user_id=user_id,
            short_code=short_code,
            custom_alias=custom_alias,
            expires_at=expires_at,
        )
        url.validate()
        created = await self._url_repo.create(url)

        # Cache the mapping
        ttl = expires_in_hours * 3600 if expires_in_hours else 3600
        await self._cache.cache_url(short_code, long_url, ttl=ttl)

        return created
