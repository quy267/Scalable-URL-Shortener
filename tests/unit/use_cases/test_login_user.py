"""Unit tests for LoginUser use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.entities.user import User
from src.domain.exceptions import InvalidCredentialsError, UserNotFoundError
from src.infrastructure.auth.jwt_handler import hash_password
from src.use_cases.login_user import LoginUser


@pytest.fixture
def mock_cache():
    return AsyncMock()


class TestLoginUser:
    async def test_successful_login(self, mock_cache):
        hashed = hash_password("password123")
        user = User(id="user123", email="test@example.com", hashed_password=hashed)
        repo = AsyncMock()
        repo.get_by_email = AsyncMock(return_value=user)

        use_case = LoginUser(repo, mock_cache)
        result = await use_case.execute("test@example.com", "password123")

        assert "access_token" in result
        assert "refresh_token" in result
        mock_cache.store_refresh_token.assert_called_once()

    async def test_user_not_found(self, mock_cache):
        repo = AsyncMock()
        repo.get_by_email = AsyncMock(return_value=None)

        use_case = LoginUser(repo, mock_cache)
        with pytest.raises(UserNotFoundError):
            await use_case.execute("nobody@example.com", "password123")

    async def test_wrong_password(self, mock_cache):
        hashed = hash_password("correct-password")
        user = User(id="user123", email="test@example.com", hashed_password=hashed)
        repo = AsyncMock()
        repo.get_by_email = AsyncMock(return_value=user)

        use_case = LoginUser(repo, mock_cache)
        with pytest.raises(InvalidCredentialsError):
            await use_case.execute("test@example.com", "wrong-password")
