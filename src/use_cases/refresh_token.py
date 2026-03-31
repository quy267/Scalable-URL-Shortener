"""Refresh token use case."""

import jwt

from src.domain.exceptions import InvalidCredentialsError
from src.infrastructure.auth.jwt_handler import create_access_token, decode_token
from src.infrastructure.cache.redis_cache_service import RedisCacheService


class RefreshToken:
    """Handle access token refresh via refresh token."""

    def __init__(self, cache: RedisCacheService):
        self._cache = cache

    async def execute(self, refresh_token_str: str) -> dict:
        """Verify refresh token and return new access token."""
        try:
            payload = decode_token(refresh_token_str)
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError) as e:
            raise InvalidCredentialsError("Invalid or expired refresh token") from e

        if payload.get("type") != "refresh":
            raise InvalidCredentialsError("Token is not a refresh token")

        user_id = payload["sub"]
        stored_token = await self._cache.get_refresh_token(user_id)
        if stored_token != refresh_token_str:
            raise InvalidCredentialsError("Refresh token has been revoked")

        access_token = create_access_token(user_id, payload.get("email", ""))
        return {
            "access_token": access_token,
            "token_type": "bearer",
        }
