"""Celery tasks for async click recording and URL cleanup."""

from datetime import datetime, timezone

from pymongo import MongoClient

from src.config import get_settings
from src.infrastructure.celery.celery_app import celery_app


def _get_sync_db():
    """Get synchronous MongoDB connection for Celery workers."""
    settings = get_settings()
    client = MongoClient(settings.mongo_uri)
    return client[settings.mongo_db_name], client


@celery_app.task(name="record_click", ignore_result=True)
def record_click(short_code: str, ip: str = None, user_agent: str = None, referrer: str = None):
    """Record a click event asynchronously. Called from redirect use case."""
    db, client = _get_sync_db()
    try:
        db.clicks.insert_one({
            "short_code": short_code,
            "timestamp": datetime.now(timezone.utc),
            "ip": ip,
            "user_agent": user_agent,
            "referrer": referrer,
        })
        db.urls.update_one({"short_code": short_code}, {"$inc": {"click_count": 1}})
    finally:
        client.close()


@celery_app.task(name="cleanup_expired_urls", ignore_result=True)
def cleanup_expired_urls():
    """Deactivate expired URLs. Scheduled via Celery Beat."""
    db, client = _get_sync_db()
    try:
        result = db.urls.update_many(
            {"expires_at": {"$lte": datetime.now(timezone.utc)}, "is_active": True},
            {"$set": {"is_active": False}},
        )
        return f"Deactivated {result.modified_count} expired URLs"
    finally:
        client.close()
