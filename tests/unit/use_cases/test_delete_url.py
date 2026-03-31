"""Unit tests for DeleteURL use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.entities.url import URL
from src.domain.exceptions import UnauthorizedError, URLNotFoundError
from src.use_cases.delete_url import DeleteURL


class TestDeleteURL:
    async def test_successful_delete(self):
        url = URL(long_url="https://example.com", user_id="user1", short_code="abc123")
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=url)
        cache = AsyncMock()

        use_case = DeleteURL(repo, cache)
        await use_case.execute("abc123", "user1")

        repo.delete.assert_called_once_with("abc123")
        cache.invalidate_url.assert_called_once_with("abc123")

    async def test_not_found_raises(self):
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=None)
        cache = AsyncMock()

        use_case = DeleteURL(repo, cache)
        with pytest.raises(URLNotFoundError):
            await use_case.execute("nonexistent", "user1")

    async def test_wrong_owner_raises(self):
        url = URL(long_url="https://example.com", user_id="owner1", short_code="abc123")
        repo = AsyncMock()
        repo.get_by_short_code = AsyncMock(return_value=url)
        cache = AsyncMock()

        use_case = DeleteURL(repo, cache)
        with pytest.raises(UnauthorizedError):
            await use_case.execute("abc123", "not-owner")
