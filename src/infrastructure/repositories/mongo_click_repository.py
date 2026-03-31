"""MongoDB implementation of ClickRepository."""

from datetime import datetime
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from src.domain.entities.click_event import ClickEvent
from src.domain.repositories.click_repository import ClickRepository


class MongoClickRepository(ClickRepository):
    """Concrete ClickEvent repository backed by MongoDB."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db.clicks

    async def create(self, event: ClickEvent) -> ClickEvent:
        """Insert click event document."""
        doc = {
            "short_code": event.short_code,
            "timestamp": event.timestamp,
            "ip": event.ip,
            "user_agent": event.user_agent,
            "referrer": event.referrer,
        }
        result = await self._collection.insert_one(doc)
        event.id = str(result.inserted_id)
        return event

    async def get_by_short_code(
        self,
        short_code: str,
        skip: int = 0,
        limit: int = 50,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> list[ClickEvent]:
        """Get click events filtered by short_code, time range, paginated."""
        query: dict = {"short_code": short_code}
        if start_time or end_time:
            time_filter: dict = {}
            if start_time:
                time_filter["$gte"] = start_time
            if end_time:
                time_filter["$lte"] = end_time
            query["timestamp"] = time_filter

        cursor = (
            self._collection.find(query)
            .sort("timestamp", -1)
            .skip(skip)
            .limit(limit)
        )
        return [self._doc_to_entity(doc) async for doc in cursor]

    @staticmethod
    def _doc_to_entity(doc: dict) -> ClickEvent:
        """Convert MongoDB document to ClickEvent entity."""
        return ClickEvent(
            id=str(doc["_id"]),
            short_code=doc["short_code"],
            timestamp=doc["timestamp"],
            ip=doc.get("ip"),
            user_agent=doc.get("user_agent"),
            referrer=doc.get("referrer"),
        )
