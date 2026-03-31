"""Pydantic schemas for analytics endpoints."""

from typing import Optional

from pydantic import BaseModel


class ClickEventResponse(BaseModel):
    timestamp: str
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None


class AnalyticsResponse(BaseModel):
    short_code: str
    total_clicks: int
    period: str
    clicks: list[ClickEventResponse]
