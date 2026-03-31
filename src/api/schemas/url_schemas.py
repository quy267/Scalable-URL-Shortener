"""Pydantic schemas for URL endpoints."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    long_url: HttpUrl
    custom_alias: Optional[str] = None
    expires_in_hours: Optional[int] = None


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    long_url: str
    expires_at: Optional[datetime] = None


class URLItemResponse(BaseModel):
    short_code: str
    short_url: str
    long_url: str
    click_count: int
    is_active: bool
    created_at: datetime
    expires_at: Optional[datetime] = None


class URLListResponse(BaseModel):
    urls: list[URLItemResponse]
    skip: int
    limit: int
