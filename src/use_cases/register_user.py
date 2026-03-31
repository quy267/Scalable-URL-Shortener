"""Register user use case."""

from src.domain.entities.user import User
from src.domain.repositories.user_repository import UserRepository
from src.infrastructure.auth.jwt_handler import create_access_token, create_refresh_token, hash_password
from src.infrastructure.cache.redis_cache_service import RedisCacheService


class RegisterUser:
    """Handle new user registration."""

    def __init__(self, user_repo: UserRepository, cache: RedisCacheService):
        self._user_repo = user_repo
        self._cache = cache

    async def execute(self, email: str, password: str) -> dict:
        """Register a new user and return JWT tokens."""
        user = User(email=email, hashed_password=hash_password(password))
        user.validate()
        created = await self._user_repo.create(user)

        access_token = create_access_token(created.id, created.email)
        refresh_token = create_refresh_token(created.id)
        await self._cache.store_refresh_token(created.id, refresh_token, ttl=7 * 24 * 3600)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
