"""Unit tests for the ClickEvent entity."""

from datetime import datetime, timezone

from src.domain.entities.click_event import ClickEvent


class TestClickEventCreation:
    def test_create_with_required_fields(self):
        event = ClickEvent(short_code="abc123")
        assert event.short_code == "abc123"
        assert event.ip is None
        assert event.user_agent is None
        assert event.referrer is None
        assert event.id is None

    def test_create_with_all_fields(self):
        event = ClickEvent(
            short_code="abc123",
            ip="192.168.1.1",
            user_agent="Mozilla/5.0",
            referrer="https://google.com",
        )
        assert event.ip == "192.168.1.1"
        assert event.user_agent == "Mozilla/5.0"
        assert event.referrer == "https://google.com"

    def test_timestamp_auto_set(self):
        event = ClickEvent(short_code="abc123")
        assert event.timestamp is not None
        assert event.timestamp.tzinfo is not None

    def test_timestamp_is_utc(self):
        before = datetime.now(timezone.utc)
        event = ClickEvent(short_code="abc123")
        after = datetime.now(timezone.utc)
        assert before <= event.timestamp <= after
