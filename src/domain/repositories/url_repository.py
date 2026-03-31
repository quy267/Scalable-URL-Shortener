"""Abstract URL repository interface."""

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.url import URL


class URLRepository(ABC):
    """Interface for URL persistence operations."""

    @abstractmethod
    async def create(self, url: URL) -> URL:
        """Persist a new URL entity. Returns entity with id set."""

    @abstractmethod
    async def get_by_short_code(self, short_code: str) -> Optional[URL]:
        """Find URL by short_code. Returns None if not found."""

    @abstractmethod
    async def get_by_user_id(self, user_id: str, skip: int = 0, limit: int = 20) -> list[URL]:
        """List URLs owned by user, paginated."""

    @abstractmethod
    async def delete(self, short_code: str) -> bool:
        """Soft-delete URL (set is_active=False). Returns True if found."""

    @abstractmethod
    async def increment_click_count(self, short_code: str) -> None:
        """Atomically increment click_count by 1."""
