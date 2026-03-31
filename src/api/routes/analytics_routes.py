"""Analytics API routes."""

from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies import get_click_repo, get_current_user, get_url_repo
from src.api.schemas.analytics_schemas import AnalyticsResponse
from src.domain.exceptions import UnauthorizedError, URLNotFoundError
from src.infrastructure.repositories.mongo_click_repository import MongoClickRepository
from src.infrastructure.repositories.mongo_url_repository import MongoURLRepository
from src.use_cases.get_url_analytics import GetURLAnalytics

router = APIRouter(prefix="/api/urls", tags=["analytics"])


@router.get("/{short_code}/stats", response_model=AnalyticsResponse)
async def get_analytics(
    short_code: str,
    period: str = "7d",
    url_repo: MongoURLRepository = Depends(get_url_repo),
    click_repo: MongoClickRepository = Depends(get_click_repo),
    user: dict = Depends(get_current_user),
):
    try:
        use_case = GetURLAnalytics(url_repo, click_repo)
        return await use_case.execute(short_code, user["sub"], period=period)
    except URLNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    except UnauthorizedError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not own this URL")
