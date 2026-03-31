"""Abstract User repository interface."""

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.user import User


class UserRepository(ABC):
    """Interface for User persistence operations."""

    @abstractmethod
    async def create(self, user: User) -> User:
        """Persist a new User entity. Returns entity with id set."""

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Find user by email. Returns None if not found."""

    @abstractmethod
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Find user by id. Returns None if not found."""
