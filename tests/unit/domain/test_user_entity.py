"""Unit tests for the User entity."""

import pytest

from src.domain.entities.user import User


class TestUserCreation:
    def test_create_user_with_required_fields(self):
        user = User(email="test@example.com", hashed_password="hashed123")
        assert user.email == "test@example.com"
        assert user.hashed_password == "hashed123"
        assert user.is_active is True
        assert user.id is None

    def test_created_at_auto_set(self):
        user = User(email="test@example.com", hashed_password="hashed123")
        assert user.created_at is not None
        assert user.created_at.tzinfo is not None


class TestUserValidation:
    def test_valid_user(self):
        user = User(email="test@example.com", hashed_password="hashed123")
        user.validate()  # Should not raise

    def test_empty_email_raises(self):
        user = User(email="", hashed_password="hashed123")
        with pytest.raises(ValueError, match="Valid email"):
            user.validate()

    def test_invalid_email_no_at_raises(self):
        user = User(email="invalid-email", hashed_password="hashed123")
        with pytest.raises(ValueError, match="Valid email"):
            user.validate()

    def test_empty_password_raises(self):
        user = User(email="test@example.com", hashed_password="")
        with pytest.raises(ValueError, match="hashed_password is required"):
            user.validate()
