"""ClickEvent entity for tracking URL visits."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class ClickEvent:
    """Represents a single click/visit on a shortened URL."""

    short_code: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    id: Optional[str] = None
