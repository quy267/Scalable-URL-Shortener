"""Unit tests for RegisterUser use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.exceptions import DuplicateEmailError
from src.use_cases.register_user import RegisterUser


@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.create = AsyncMock(side_effect=lambda u: setattr(u, "id", "user123") or u)
    return repo


@pytest.fixture
def mock_cache():
    return AsyncMock()


class TestRegisterUser:
    async def test_successful_registration(self, mock_user_repo, mock_cache):
        use_case = RegisterUser(mock_user_repo, mock_cache)
        result = await use_case.execute("test@example.com", "password123")

        assert "access_token" in result
        assert "refresh_token" in result
        assert result["token_type"] == "bearer"
        mock_user_repo.create.assert_called_once()
        mock_cache.store_refresh_token.assert_called_once()

    async def test_duplicate_email_propagates(self, mock_user_repo, mock_cache):
        mock_user_repo.create.side_effect = DuplicateEmailError("exists")
        use_case = RegisterUser(mock_user_repo, mock_cache)

        with pytest.raises(DuplicateEmailError):
            await use_case.execute("dup@example.com", "password123")

    async def test_invalid_email_raises(self, mock_user_repo, mock_cache):
        use_case = RegisterUser(mock_user_repo, mock_cache)

        with pytest.raises(ValueError, match="Valid email"):
            await use_case.execute("not-an-email", "password123")
