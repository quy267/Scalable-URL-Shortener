"""Unit tests for CreateShortURL use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.exceptions import DuplicateShortCodeError
from src.use_cases.create_short_url import CreateShortURL


@pytest.fixture
def mock_url_repo():
    repo = AsyncMock()
    repo.create = AsyncMock(side_effect=lambda u: setattr(u, "id", "url123") or u)
    return repo


@pytest.fixture
def mock_cache():
    cache = AsyncMock()
    cache.increment_counter = AsyncMock(return_value=1000)
    return cache


class TestCreateShortURL:
    async def test_auto_generate_short_code(self, mock_url_repo, mock_cache):
        use_case = CreateShortURL(mock_url_repo, mock_cache)
        result = await use_case.execute("https://example.com", "user1")

        assert result.short_code != ""
        assert result.long_url == "https://example.com"
        mock_cache.increment_counter.assert_called_once()
        mock_cache.cache_url.assert_called_once()

    async def test_custom_alias(self, mock_url_repo, mock_cache):
        use_case = CreateShortURL(mock_url_repo, mock_cache)
        result = await use_case.execute("https://example.com", "user1", custom_alias="mylink")

        assert result.short_code == "mylink"
        assert result.custom_alias == "mylink"
        mock_cache.increment_counter.assert_not_called()

    async def test_with_expiry(self, mock_url_repo, mock_cache):
        use_case = CreateShortURL(mock_url_repo, mock_cache)
        result = await use_case.execute("https://example.com", "user1", expires_in_hours=24)

        assert result.expires_at is not None

    async def test_duplicate_short_code_propagates(self, mock_url_repo, mock_cache):
        mock_url_repo.create.side_effect = DuplicateShortCodeError("exists")
        use_case = CreateShortURL(mock_url_repo, mock_cache)

        with pytest.raises(DuplicateShortCodeError):
            await use_case.execute("https://example.com", "user1", custom_alias="taken")

    async def test_invalid_url_raises(self, mock_url_repo, mock_cache):
        use_case = CreateShortURL(mock_url_repo, mock_cache)

        with pytest.raises(ValueError):
            await use_case.execute("not-a-url", "user1")
