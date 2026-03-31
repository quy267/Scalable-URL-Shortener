"""URL API routes: shorten, redirect, delete, list."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from starlette.requests import Request as StarletteRequest

from src.api.dependencies import get_cache, get_current_user, get_url_repo
from src.api.schemas.url_schemas import ShortenRequest, ShortenResponse, URLItemResponse, URLListResponse
from src.domain.exceptions import DuplicateShortCodeError, UnauthorizedError, URLExpiredError, URLNotFoundError
from src.infrastructure.cache.redis_cache_service import RedisCacheService
from src.infrastructure.repositories.mongo_url_repository import MongoURLRepository
from src.use_cases.create_short_url import CreateShortURL
from src.use_cases.delete_url import DeleteURL
from src.use_cases.list_user_urls import ListUserURLs
from src.use_cases.redirect_url import RedirectURL

router = APIRouter()


@router.post("/api/urls/shorten", response_model=ShortenResponse, status_code=status.HTTP_201_CREATED)
async def shorten_url(
    body: ShortenRequest,
    request: Request,
    url_repo: MongoURLRepository = Depends(get_url_repo),
    cache: RedisCacheService = Depends(get_cache),
    user: dict = Depends(get_current_user),
):
    try:
        use_case = CreateShortURL(url_repo, cache)
        url = await use_case.execute(
            long_url=str(body.long_url),
            user_id=user["sub"],
            custom_alias=body.custom_alias,
            expires_in_hours=body.expires_in_hours,
        )
        base_url = request.app.state.settings.base_url
        return ShortenResponse(
            short_code=url.short_code,
            short_url=f"{base_url}/{url.short_code}",
            long_url=url.long_url,
            expires_at=url.expires_at,
        )
    except DuplicateShortCodeError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Short code already exists")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{short_code}")
async def redirect(
    short_code: str,
    request: StarletteRequest,
    url_repo: MongoURLRepository = Depends(get_url_repo),
    cache: RedisCacheService = Depends(get_cache),
):
    try:
        use_case = RedirectURL(url_repo, cache)
        long_url = await use_case.execute(short_code)

        # Dispatch async click tracking via Celery
        try:
            from src.infrastructure.celery.tasks import record_click

            record_click.delay(
                short_code,
                ip=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                referrer=request.headers.get("referer"),
            )
        except Exception:
            pass  # Don't block redirect if Celery is unavailable

        return RedirectResponse(url=long_url, status_code=status.HTTP_302_FOUND)
    except URLNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    except URLExpiredError:
        raise HTTPException(status_code=status.HTTP_410_GONE, detail="URL has expired")


@router.delete("/api/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url(
    short_code: str,
    url_repo: MongoURLRepository = Depends(get_url_repo),
    cache: RedisCacheService = Depends(get_cache),
    user: dict = Depends(get_current_user),
):
    try:
        use_case = DeleteURL(url_repo, cache)
        await use_case.execute(short_code, user["sub"])
    except URLNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    except UnauthorizedError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not own this URL")


@router.get("/api/urls/", response_model=URLListResponse)
async def list_urls(
    skip: int = 0,
    limit: int = 20,
    request: Request = None,
    url_repo: MongoURLRepository = Depends(get_url_repo),
    user: dict = Depends(get_current_user),
):
    use_case = ListUserURLs(url_repo)
    urls = await use_case.execute(user["sub"], skip=skip, limit=limit)
    base_url = request.app.state.settings.base_url
    return URLListResponse(
        urls=[
            URLItemResponse(
                short_code=u.short_code,
                short_url=f"{base_url}/{u.short_code}",
                long_url=u.long_url,
                click_count=u.click_count,
                is_active=u.is_active,
                created_at=u.created_at,
                expires_at=u.expires_at,
            )
            for u in urls
        ],
        skip=skip,
        limit=limit,
    )
