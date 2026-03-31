"""Shared test fixtures for all test types."""

from collections.abc import AsyncGenerator

import pytest
import redis.asyncio as aioredis
from httpx import ASGITransport, AsyncClient
from motor.motor_asyncio import AsyncIOMotorClient

from src.config import Settings
from src.infrastructure.database.mongodb_client import create_indexes
from src.main import create_app

# Test config pointing to docker-compose.test.yml services
TEST_MONGO_URI = "mongodb://localhost:27018"
TEST_MONGO_DB = "url_shortener_test"
TEST_REDIS_URL = "redis://localhost:6380/0"


@pytest.fixture
def test_settings() -> Settings:
    """Test settings with test-specific connection strings."""
    return Settings(
        mongo_uri=TEST_MONGO_URI,
        mongo_db_name=TEST_MONGO_DB,
        redis_url=TEST_REDIS_URL,
        celery_broker_url="redis://localhost:6380/1",
        celery_result_backend="redis://localhost:6380/1",
        jwt_secret="test-secret-key-minimum-32-bytes-long",
        base_url="http://testserver",
    )


@pytest.fixture
async def mongo_client() -> AsyncGenerator[AsyncIOMotorClient, None]:
    """Async MongoDB client connected to test instance."""
    client = AsyncIOMotorClient(TEST_MONGO_URI)
    yield client
    client.close()


@pytest.fixture
async def mongo_db(mongo_client: AsyncIOMotorClient):
    """Clean MongoDB test database — dropped after each test."""
    db = mongo_client[TEST_MONGO_DB]
    await create_indexes(db)
    yield db
    await mongo_client.drop_database(TEST_MONGO_DB)


@pytest.fixture
async def redis_client() -> AsyncGenerator[aioredis.Redis, None]:
    """Async Redis client connected to test instance — flushed after each test."""
    client = aioredis.from_url(TEST_REDIS_URL, decode_responses=True)
    yield client
    await client.flushdb()
    await client.aclose()


@pytest.fixture
async def app(test_settings: Settings):
    """FastAPI app configured for testing."""
    test_app = create_app()
    test_app.state.settings = test_settings

    # Override DB/Redis connections for tests
    mongo = AsyncIOMotorClient(test_settings.mongo_uri)
    test_app.state.mongo_client = mongo
    test_app.state.db = mongo[test_settings.mongo_db_name]
    test_app.state.redis = aioredis.from_url(test_settings.redis_url, decode_responses=True)
    await create_indexes(test_app.state.db)

    yield test_app

    await test_app.state.redis.flushdb()
    await test_app.state.redis.aclose()
    await mongo.drop_database(test_settings.mongo_db_name)
    mongo.close()


@pytest.fixture
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    """httpx AsyncClient for E2E API testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
