"""Integration tests for MongoURLRepository."""

import pytest

from src.domain.entities.url import URL
from src.domain.exceptions import DuplicateShortCodeError
from src.infrastructure.repositories.mongo_url_repository import MongoURLRepository


@pytest.fixture
def url_repo(mongo_db):
    return MongoURLRepository(mongo_db)


class TestMongoURLRepository:
    async def test_create_and_get_by_short_code(self, url_repo):
        url = URL(long_url="https://example.com", user_id="user1", short_code="abc123")
        created = await url_repo.create(url)
        assert created.id is not None

        found = await url_repo.get_by_short_code("abc123")
        assert found is not None
        assert found.long_url == "https://example.com"
        assert found.short_code == "abc123"

    async def test_get_nonexistent_returns_none(self, url_repo):
        result = await url_repo.get_by_short_code("nonexistent")
        assert result is None

    async def test_duplicate_short_code_raises(self, url_repo):
        url1 = URL(long_url="https://example.com", user_id="user1", short_code="dup123")
        await url_repo.create(url1)

        url2 = URL(long_url="https://other.com", user_id="user2", short_code="dup123")
        with pytest.raises(DuplicateShortCodeError):
            await url_repo.create(url2)

    async def test_get_by_user_id_paginated(self, url_repo):
        for i in range(5):
            url = URL(long_url=f"https://example.com/{i}", user_id="user1", short_code=f"code{i}")
            await url_repo.create(url)

        page1 = await url_repo.get_by_user_id("user1", skip=0, limit=3)
        assert len(page1) == 3

        page2 = await url_repo.get_by_user_id("user1", skip=3, limit=3)
        assert len(page2) == 2

    async def test_delete_soft_deletes(self, url_repo):
        url = URL(long_url="https://example.com", user_id="user1", short_code="del123")
        await url_repo.create(url)

        result = await url_repo.delete("del123")
        assert result is True

        found = await url_repo.get_by_short_code("del123")
        assert found is not None
        assert found.is_active is False

    async def test_delete_nonexistent_returns_false(self, url_repo):
        result = await url_repo.delete("nonexistent")
        assert result is False

    async def test_increment_click_count(self, url_repo):
        url = URL(long_url="https://example.com", user_id="user1", short_code="click1")
        await url_repo.create(url)

        await url_repo.increment_click_count("click1")
        await url_repo.increment_click_count("click1")

        found = await url_repo.get_by_short_code("click1")
        assert found.click_count == 2
