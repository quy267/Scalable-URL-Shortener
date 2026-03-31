"""FastAPI dependency injection providers."""

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.infrastructure.auth.jwt_handler import decode_token
from src.infrastructure.cache.redis_cache_service import RedisCacheService
from src.infrastructure.repositories.mongo_click_repository import MongoClickRepository
from src.infrastructure.repositories.mongo_url_repository import MongoURLRepository
from src.infrastructure.repositories.mongo_user_repository import MongoUserRepository

security = HTTPBearer()


def get_url_repo(request: Request) -> MongoURLRepository:
    return MongoURLRepository(request.app.state.db)


def get_user_repo(request: Request) -> MongoUserRepository:
    return MongoUserRepository(request.app.state.db)


def get_click_repo(request: Request) -> MongoClickRepository:
    return MongoClickRepository(request.app.state.db)


def get_cache(request: Request) -> RedisCacheService:
    return RedisCacheService(request.app.state.redis)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """Extract and verify JWT from Authorization header. Returns token payload."""
    try:
        payload = decode_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    return payload
