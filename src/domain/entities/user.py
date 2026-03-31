"""User entity for the domain layer."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class User:
    """Represents a registered user."""

    email: str
    hashed_password: str
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    id: Optional[str] = None

    def validate(self) -> None:
        """Validate user fields. Raises ValueError on invalid data."""
        if not self.email or "@" not in self.email:
            raise ValueError("Valid email is required")
        if not self.hashed_password:
            raise ValueError("hashed_password is required")
