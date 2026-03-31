"""Unit tests for RedirectURL use case."""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from src.domain.entities.url import URL
from src.domain.exceptions import URLExpiredError, URLNotFoundError
from src.use_cases.redirect_url import RedirectURL


class TestRedirectURL:
    async def test_cache_hit(self):
        repo = AsyncMock()
        cache = AsyncMock()
        cache.get_cached_url = AsyncMock(return_value="https://example.com")

        use_case = RedirectURL(repo, cache)
        result = await use_case.execute("abc123")

        assert result == "https://example.com"
        repo.get_by_short_code.assert_not_called()

    async def test_cache_miss_hits_db(self):
        url = URL(long_url="https://example.com", user_id="u1", short_code="abc123")
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=url)
        cache = AsyncMock()
        cache.get_cached_url = AsyncMock(return_value=None)

        use_case = RedirectURL(repo, cache)
        result = await use_case.execute("abc123")

        assert result == "https://example.com"
        cache.cache_url.assert_called_once()

    async def test_not_found_raises(self):
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=None)
        cache = AsyncMock()
        cache.get_cached_url = AsyncMock(return_value=None)

        use_case = RedirectURL(repo, cache)
        with pytest.raises(URLNotFoundError):
            await use_case.execute("nonexistent")

    async def test_inactive_raises(self):
        url = URL(long_url="https://example.com", user_id="u1", short_code="abc123", is_active=False)
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=url)
        cache = AsyncMock()
        cache.get_cached_url = AsyncMock(return_value=None)

        use_case = RedirectURL(repo, cache)
        with pytest.raises(URLNotFoundError):
            await use_case.execute("abc123")

    async def test_expired_raises(self):
        url = URL(
            long_url="https://example.com",
            user_id="u1",
            short_code="abc123",
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=url)
        cache = AsyncMock()
        cache.get_cached_url = AsyncMock(return_value=None)

        use_case = RedirectURL(repo, cache)
        with pytest.raises(URLExpiredError):
            await use_case.execute("abc123")
