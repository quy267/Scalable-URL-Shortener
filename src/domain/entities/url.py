"""URL entity for the domain layer."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class URL:
    """Represents a shortened URL."""

    long_url: str
    user_id: str
    short_code: str = ""
    custom_alias: Optional[str] = None
    expires_at: Optional[datetime] = None
    click_count: int = 0
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    id: Optional[str] = None

    @property
    def is_expired(self) -> bool:
        """Check if URL has passed its expiration time."""
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) >= self.expires_at

    def validate(self) -> None:
        """Validate URL fields. Raises ValueError on invalid data."""
        if not self.long_url:
            raise ValueError("long_url is required")
        if not self.long_url.startswith(("http://", "https://")):
            raise ValueError("long_url must start with http:// or https://")
        if self.custom_alias is not None:
            if len(self.custom_alias) < 3 or len(self.custom_alias) > 20:
                raise ValueError("custom_alias must be 3-20 characters")
            if not self.custom_alias.isalnum():
                raise ValueError("custom_alias must be alphanumeric")
