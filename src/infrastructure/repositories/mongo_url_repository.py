"""MongoDB implementation of URLRepository."""

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from src.domain.entities.url import URL
from src.domain.exceptions import DuplicateShortCodeError
from src.domain.repositories.url_repository import URLRepository


class MongoURLRepository(URLRepository):
    """Concrete URL repository backed by MongoDB."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db.urls

    async def create(self, url: URL) -> URL:
        """Insert URL document. Raises DuplicateShortCodeError on conflict."""
        doc = {
            "short_code": url.short_code,
            "long_url": url.long_url,
            "user_id": url.user_id,
            "custom_alias": url.custom_alias,
            "expires_at": url.expires_at,
            "click_count": url.click_count,
            "is_active": url.is_active,
            "created_at": url.created_at,
        }
        try:
            result = await self._collection.insert_one(doc)
            url.id = str(result.inserted_id)
            return url
        except DuplicateKeyError:
            raise DuplicateShortCodeError(f"Short code '{url.short_code}' already exists")

    async def get_by_short_code(self, short_code: str) -> Optional[URL]:
        """Find active URL by short_code."""
        doc = await self._collection.find_one({"short_code": short_code})
        if doc is None:
            return None
        return self._doc_to_entity(doc)

    async def get_by_user_id(self, user_id: str, skip: int = 0, limit: int = 20) -> list[URL]:
        """List URLs by user, paginated, most recent first."""
        query = {"user_id": user_id, "is_active": True}
        cursor = self._collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
        return [self._doc_to_entity(doc) async for doc in cursor]

    async def delete(self, short_code: str) -> bool:
        """Soft-delete by setting is_active=False."""
        result = await self._collection.update_one(
            {"short_code": short_code, "is_active": True},
            {"$set": {"is_active": False}},
        )
        return result.modified_count > 0

    async def increment_click_count(self, short_code: str) -> None:
        """Atomically increment click_count."""
        await self._collection.update_one(
            {"short_code": short_code},
            {"$inc": {"click_count": 1}},
        )

    @staticmethod
    def _doc_to_entity(doc: dict) -> URL:
        """Convert MongoDB document to URL entity."""
        return URL(
            id=str(doc["_id"]),
            short_code=doc["short_code"],
            long_url=doc["long_url"],
            user_id=doc["user_id"],
            custom_alias=doc.get("custom_alias"),
            expires_at=doc.get("expires_at"),
            click_count=doc.get("click_count", 0),
            is_active=doc.get("is_active", True),
            created_at=doc["created_at"],
        )
