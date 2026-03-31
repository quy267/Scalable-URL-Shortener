"""Get URL analytics use case."""

from datetime import datetime, timedelta, timezone

from src.domain.exceptions import UnauthorizedError, URLNotFoundError
from src.domain.repositories.click_repository import ClickRepository
from src.domain.repositories.url_repository import URLRepository


class GetURLAnalytics:
    """Retrieve click analytics for a shortened URL."""

    def __init__(self, url_repo: URLRepository, click_repo: ClickRepository):
        self._url_repo = url_repo
        self._click_repo = click_repo

    async def execute(self, short_code: str, user_id: str, period: str = "7d") -> dict:
        """Get analytics for a URL. Only the owner can view."""
        url = await self._url_repo.get_by_short_code(short_code)
        if url is None:
            raise URLNotFoundError(f"URL '{short_code}' not found")

        if url.user_id != user_id:
            raise UnauthorizedError("You do not own this URL")

        start_time = self._parse_period(period)
        clicks = await self._click_repo.get_by_short_code(
            short_code, start_time=start_time, limit=100
        )

        return {
            "short_code": short_code,
            "total_clicks": url.click_count,
            "period": period,
            "clicks": [
                {
                    "timestamp": c.timestamp.isoformat(),
                    "ip": c.ip,
                    "user_agent": c.user_agent,
                    "referrer": c.referrer,
                }
                for c in clicks
            ],
        }

    @staticmethod
    def _parse_period(period: str) -> datetime:
        """Convert period string to start datetime."""
        now = datetime.now(timezone.utc)
        mapping = {"24h": timedelta(hours=24), "7d": timedelta(days=7), "30d": timedelta(days=30)}
        delta = mapping.get(period, timedelta(days=7))
        return now - delta
