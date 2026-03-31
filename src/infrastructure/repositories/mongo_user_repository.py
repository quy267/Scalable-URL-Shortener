"""MongoDB implementation of UserRepository."""

from typing import Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from src.domain.entities.user import User
from src.domain.exceptions import DuplicateEmailError
from src.domain.repositories.user_repository import UserRepository


class MongoUserRepository(UserRepository):
    """Concrete User repository backed by MongoDB."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db.users

    async def create(self, user: User) -> User:
        """Insert user document. Raises DuplicateEmailError on conflict."""
        doc = {
            "email": user.email,
            "hashed_password": user.hashed_password,
            "is_active": user.is_active,
            "created_at": user.created_at,
        }
        try:
            result = await self._collection.insert_one(doc)
            user.id = str(result.inserted_id)
            return user
        except DuplicateKeyError:
            raise DuplicateEmailError(f"Email '{user.email}' is already registered")

    async def get_by_email(self, email: str) -> Optional[User]:
        """Find user by email."""
        doc = await self._collection.find_one({"email": email})
        if doc is None:
            return None
        return self._doc_to_entity(doc)

    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Find user by ObjectId string."""
        try:
            doc = await self._collection.find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None
        if doc is None:
            return None
        return self._doc_to_entity(doc)

    @staticmethod
    def _doc_to_entity(doc: dict) -> User:
        """Convert MongoDB document to User entity."""
        return User(
            id=str(doc["_id"]),
            email=doc["email"],
            hashed_password=doc["hashed_password"],
            is_active=doc.get("is_active", True),
            created_at=doc["created_at"],
        )
