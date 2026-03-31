"""Integration tests for MongoUserRepository."""

import pytest

from src.domain.entities.user import User
from src.domain.exceptions import DuplicateEmailError
from src.infrastructure.repositories.mongo_user_repository import MongoUserRepository


@pytest.fixture
def user_repo(mongo_db):
    return MongoUserRepository(mongo_db)


class TestMongoUserRepository:
    async def test_create_and_get_by_email(self, user_repo):
        user = User(email="test@example.com", hashed_password="hashed123")
        created = await user_repo.create(user)
        assert created.id is not None

        found = await user_repo.get_by_email("test@example.com")
        assert found is not None
        assert found.email == "test@example.com"

    async def test_get_by_id(self, user_repo):
        user = User(email="byid@example.com", hashed_password="hashed123")
        created = await user_repo.create(user)

        found = await user_repo.get_by_id(created.id)
        assert found is not None
        assert found.email == "byid@example.com"

    async def test_get_by_id_invalid_returns_none(self, user_repo):
        result = await user_repo.get_by_id("invalid-id")
        assert result is None

    async def test_get_nonexistent_email_returns_none(self, user_repo):
        result = await user_repo.get_by_email("nobody@example.com")
        assert result is None

    async def test_duplicate_email_raises(self, user_repo):
        user1 = User(email="dup@example.com", hashed_password="hashed1")
        await user_repo.create(user1)

        user2 = User(email="dup@example.com", hashed_password="hashed2")
        with pytest.raises(DuplicateEmailError):
            await user_repo.create(user2)
