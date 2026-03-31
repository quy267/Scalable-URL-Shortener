"""List user URLs use case."""

from src.domain.entities.url import URL
from src.domain.repositories.url_repository import URLRepository


class ListUserURLs:
    """Handle listing URLs owned by a user."""

    def __init__(self, url_repo: URLRepository):
        self._url_repo = url_repo

    async def execute(self, user_id: str, skip: int = 0, limit: int = 20) -> list[URL]:
        """Return paginated list of user's URLs."""
        return await self._url_repo.get_by_user_id(user_id, skip=skip, limit=limit)
