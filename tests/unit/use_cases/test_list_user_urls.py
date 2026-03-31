"""Unit tests for ListUserURLs use case."""

from unittest.mock import AsyncMock

from src.domain.entities.url import URL
from src.use_cases.list_user_urls import ListUserURLs


class TestListUserURLs:
    async def test_returns_paginated_list(self):
        urls = [URL(long_url=f"https://example.com/{i}", user_id="u1", short_code=f"c{i}") for i in range(3)]
        repo = AsyncMock()
        repo.get_by_user_id = AsyncMock(return_value=urls)

        use_case = ListUserURLs(repo)
        result = await use_case.execute("u1", skip=0, limit=20)

        assert len(result) == 3
        repo.get_by_user_id.assert_called_once_with("u1", skip=0, limit=20)

    async def test_empty_list(self):
        repo = AsyncMock()
        repo.get_by_user_id = AsyncMock(return_value=[])

        use_case = ListUserURLs(repo)
        result = await use_case.execute("u1")

        assert result == []
