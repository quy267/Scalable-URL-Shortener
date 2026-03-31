"""Login user use case."""

from src.domain.exceptions import InvalidCredentialsError, UserNotFoundError
from src.domain.repositories.user_repository import UserRepository
from src.infrastructure.auth.jwt_handler import create_access_token, create_refresh_token, verify_password
from src.infrastructure.cache.redis_cache_service import RedisCacheService


class LoginUser:
    """Handle user login with email and password."""

    def __init__(self, user_repo: UserRepository, cache: RedisCacheService):
        self._user_repo = user_repo
        self._cache = cache

    async def execute(self, email: str, password: str) -> dict:
        """Authenticate user and return JWT tokens."""
        user = await self._user_repo.get_by_email(email)
        if user is None:
            raise UserNotFoundError(f"No user with email '{email}'")

        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Invalid password")

        access_token = create_access_token(user.id, user.email)
        refresh_token = create_refresh_token(user.id)
        await self._cache.store_refresh_token(user.id, refresh_token, ttl=7 * 24 * 3600)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
