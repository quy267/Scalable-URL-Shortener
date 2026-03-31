"""Unit tests for RefreshToken use case."""

from unittest.mock import AsyncMock

import pytest

from src.domain.exceptions import InvalidCredentialsError
from src.infrastructure.auth.jwt_handler import create_access_token, create_refresh_token
from src.use_cases.refresh_token import RefreshToken


class TestRefreshToken:
    async def test_successful_refresh(self):
        refresh = create_refresh_token("user123")
        cache = AsyncMock()
        cache.get_refresh_token = AsyncMock(return_value=refresh)

        use_case = RefreshToken(cache)
        result = await use_case.execute(refresh)

        assert "access_token" in result
        assert result["token_type"] == "bearer"

    async def test_revoked_token_raises(self):
        refresh = create_refresh_token("user123")
        cache = AsyncMock()
        cache.get_refresh_token = AsyncMock(return_value="different-token")

        use_case = RefreshToken(cache)
        with pytest.raises(InvalidCredentialsError, match="revoked"):
            await use_case.execute(refresh)

    async def test_invalid_token_raises(self):
        cache = AsyncMock()
        use_case = RefreshToken(cache)

        with pytest.raises(InvalidCredentialsError):
            await use_case.execute("invalid.jwt.token")

    async def test_access_token_rejected_as_refresh(self):
        access = create_access_token("user123", "test@example.com")
        cache = AsyncMock()

        use_case = RefreshToken(cache)
        with pytest.raises(InvalidCredentialsError, match="not a refresh token"):
            await use_case.execute(access)
