"""Integration tests for MongoClickRepository."""

from datetime import datetime, timedelta, timezone

import pytest

from src.domain.entities.click_event import ClickEvent
from src.infrastructure.repositories.mongo_click_repository import MongoClickRepository


@pytest.fixture
def click_repo(mongo_db):
    return MongoClickRepository(mongo_db)


class TestMongoClickRepository:
    async def test_create_click_event(self, click_repo):
        event = ClickEvent(short_code="abc123", ip="1.2.3.4", user_agent="Mozilla/5.0")
        created = await click_repo.create(event)
        assert created.id is not None

    async def test_get_by_short_code(self, click_repo):
        for i in range(3):
            event = ClickEvent(short_code="clicks1", ip=f"1.2.3.{i}")
            await click_repo.create(event)

        results = await click_repo.get_by_short_code("clicks1")
        assert len(results) == 3

    async def test_get_by_short_code_pagination(self, click_repo):
        for i in range(5):
            event = ClickEvent(short_code="paged1", ip=f"1.2.3.{i}")
            await click_repo.create(event)

        page = await click_repo.get_by_short_code("paged1", skip=0, limit=2)
        assert len(page) == 2

    async def test_get_by_short_code_time_range(self, click_repo):
        now = datetime.now(timezone.utc)
        old_event = ClickEvent(short_code="timed1", timestamp=now - timedelta(days=10))
        recent_event = ClickEvent(short_code="timed1", timestamp=now - timedelta(hours=1))
        await click_repo.create(old_event)
        await click_repo.create(recent_event)

        results = await click_repo.get_by_short_code(
            "timed1",
            start_time=now - timedelta(days=1),
        )
        assert len(results) == 1

    async def test_get_empty_results(self, click_repo):
        results = await click_repo.get_by_short_code("nonexistent")
        assert results == []
