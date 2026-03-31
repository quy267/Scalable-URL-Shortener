"""Auth API routes: register, login, refresh."""

from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies import get_cache, get_user_repo
from src.api.schemas.auth_schemas import (
    AccessTokenResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from src.domain.exceptions import DuplicateEmailError, InvalidCredentialsError, UserNotFoundError
from src.infrastructure.cache.redis_cache_service import RedisCacheService
from src.infrastructure.repositories.mongo_user_repository import MongoUserRepository
from src.use_cases.login_user import LoginUser
from src.use_cases.refresh_token import RefreshToken
from src.use_cases.register_user import RegisterUser

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    user_repo: MongoUserRepository = Depends(get_user_repo),
    cache: RedisCacheService = Depends(get_cache),
):
    try:
        use_case = RegisterUser(user_repo, cache)
        return await use_case.execute(body.email, body.password)
    except DuplicateEmailError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    user_repo: MongoUserRepository = Depends(get_user_repo),
    cache: RedisCacheService = Depends(get_cache),
):
    try:
        use_case = LoginUser(user_repo, cache)
        return await use_case.execute(body.email, body.password)
    except (UserNotFoundError, InvalidCredentialsError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(
    body: RefreshRequest,
    cache: RedisCacheService = Depends(get_cache),
):
    try:
        use_case = RefreshToken(cache)
        return await use_case.execute(body.refresh_token)
    except InvalidCredentialsError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")
