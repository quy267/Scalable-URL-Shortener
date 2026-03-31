"""MongoDB client setup and index management."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.config import get_settings


def get_mongo_client() -> AsyncIOMotorClient:
    """Create a Motor async MongoDB client."""
    settings = get_settings()
    return AsyncIOMotorClient(settings.mongo_uri)


def get_database(client: AsyncIOMotorClient) -> AsyncIOMotorDatabase:
    """Get the application database from client."""
    settings = get_settings()
    return client[settings.mongo_db_name]


async def create_indexes(db: AsyncIOMotorDatabase) -> None:
    """Create all required indexes on collections."""
    # URLs collection
    await db.urls.create_index("short_code", unique=True)
    await db.urls.create_index("user_id")
    await db.urls.create_index("expires_at", expireAfterSeconds=0)

    # Users collection
    await db.users.create_index("email", unique=True)

    # Clicks collection
    await db.clicks.create_index([("short_code", 1), ("timestamp", -1)])
