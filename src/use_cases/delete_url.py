"""Delete URL use case."""

from src.domain.exceptions import UnauthorizedError, URLNotFoundError
from src.domain.repositories.url_repository import URLRepository
from src.infrastructure.cache.redis_cache_service import RedisCacheService


class DeleteURL:
    """Handle soft-deletion of a shortened URL."""

    def __init__(self, url_repo: URLRepository, cache: RedisCacheService):
        self._url_repo = url_repo
        self._cache = cache

    async def execute(self, short_code: str, user_id: str) -> None:
        """Soft-delete URL if owned by user."""
        url = await self._url_repo.get_by_short_code(short_code)
        if url is None:
            raise URLNotFoundError(f"URL '{short_code}' not found")

        if url.user_id != user_id:
            raise UnauthorizedError("You do not own this URL")

        await self._url_repo.delete(short_code)
        await self._cache.invalidate_url(short_code)
