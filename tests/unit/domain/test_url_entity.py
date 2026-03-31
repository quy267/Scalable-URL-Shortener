"""Unit tests for the URL entity."""

from datetime import datetime, timedelta, timezone

import pytest

from src.domain.entities.url import URL


class TestURLCreation:
    def test_create_url_with_required_fields(self):
        url = URL(long_url="https://example.com", user_id="user123")
        assert url.long_url == "https://example.com"
        assert url.user_id == "user123"
        assert url.short_code == ""
        assert url.is_active is True
        assert url.click_count == 0
        assert url.custom_alias is None
        assert url.expires_at is None

    def test_create_url_with_all_fields(self):
        expires = datetime.now(timezone.utc) + timedelta(hours=24)
        url = URL(
            long_url="https://example.com/page",
            user_id="user123",
            short_code="abc123",
            custom_alias="mylink",
            expires_at=expires,
        )
        assert url.short_code == "abc123"
        assert url.custom_alias == "mylink"
        assert url.expires_at == expires

    def test_created_at_auto_set(self):
        url = URL(long_url="https://example.com", user_id="user123")
        assert url.created_at is not None
        assert url.created_at.tzinfo is not None


class TestURLExpiration:
    def test_not_expired_when_no_expiry(self):
        url = URL(long_url="https://example.com", user_id="user123")
        assert url.is_expired is False

    def test_not_expired_when_future(self):
        url = URL(
            long_url="https://example.com",
            user_id="user123",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        assert url.is_expired is False

    def test_expired_when_past(self):
        url = URL(
            long_url="https://example.com",
            user_id="user123",
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        assert url.is_expired is True


class TestURLValidation:
    def test_valid_url(self):
        url = URL(long_url="https://example.com", user_id="user123")
        url.validate()  # Should not raise

    def test_valid_http_url(self):
        url = URL(long_url="http://example.com", user_id="user123")
        url.validate()  # Should not raise

    def test_empty_long_url_raises(self):
        url = URL(long_url="", user_id="user123")
        with pytest.raises(ValueError, match="long_url is required"):
            url.validate()

    def test_invalid_scheme_raises(self):
        url = URL(long_url="ftp://example.com", user_id="user123")
        with pytest.raises(ValueError, match="must start with http"):
            url.validate()

    def test_valid_custom_alias(self):
        url = URL(long_url="https://example.com", user_id="user123", custom_alias="myLink1")
        url.validate()  # Should not raise

    def test_custom_alias_too_short(self):
        url = URL(long_url="https://example.com", user_id="user123", custom_alias="ab")
        with pytest.raises(ValueError, match="3-20 characters"):
            url.validate()

    def test_custom_alias_too_long(self):
        url = URL(long_url="https://example.com", user_id="user123", custom_alias="a" * 21)
        with pytest.raises(ValueError, match="3-20 characters"):
            url.validate()

    def test_custom_alias_non_alphanumeric(self):
        url = URL(long_url="https://example.com", user_id="user123", custom_alias="my-link")
        with pytest.raises(ValueError, match="alphanumeric"):
            url.validate()
