"""Unit tests for GetURLAnalytics use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.entities.click_event import ClickEvent
from src.domain.entities.url import URL
from src.domain.exceptions import UnauthorizedError, URLNotFoundError
from src.use_cases.get_url_analytics import GetURLAnalytics


class TestGetURLAnalytics:
    async def test_returns_analytics(self):
        url = URL(long_url="https://example.com", user_id="user1", short_code="abc123", click_count=5)
        clicks = [ClickEvent(short_code="abc123", ip="1.2.3.4")]

        url_repo = AsyncMock()
        url_repo.get_by_short_code = AsyncMock(return_value=url)
        click_repo = AsyncMock()
        click_repo.get_by_short_code = AsyncMock(return_value=clicks)

        use_case = GetURLAnalytics(url_repo, click_repo)
        result = await use_case.execute("abc123", "user1", period="7d")

        assert result["total_clicks"] == 5
        assert result["period"] == "7d"
        assert len(result["clicks"]) == 1

    async def test_url_not_found(self):
        url_repo = AsyncMock()
        url_repo.get_by_short_code = AsyncMock(return_value=None)
        click_repo = AsyncMock()

        use_case = GetURLAnalytics(url_repo, click_repo)
        with pytest.raises(URLNotFoundError):
            await use_case.execute("nonexistent", "user1")

    async def test_wrong_owner(self):
        url = URL(long_url="https://example.com", user_id="owner1", short_code="abc123")
        url_repo = AsyncMock()
        url_repo.get_by_short_code = AsyncMock(return_value=url)
        click_repo = AsyncMock()

        use_case = GetURLAnalytics(url_repo, click_repo)
        with pytest.raises(UnauthorizedError):
            await use_case.execute("abc123", "not-owner")
