"""Abstract ClickEvent repository interface."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from src.domain.entities.click_event import ClickEvent


class ClickRepository(ABC):
    """Interface for ClickEvent persistence operations."""

    @abstractmethod
    async def create(self, event: ClickEvent) -> ClickEvent:
        """Persist a new click event. Returns entity with id set."""

    @abstractmethod
    async def get_by_short_code(
        self,
        short_code: str,
        skip: int = 0,
        limit: int = 50,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> list[ClickEvent]:
        """Get click events for a short_code, paginated with optional time range."""
