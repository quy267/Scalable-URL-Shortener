"""Integration tests for analytics flow via API."""


from src.domain.entities.click_event import ClickEvent
from src.infrastructure.repositories.mongo_click_repository import MongoClickRepository


async def _register_and_get_token(client) -> str:
    resp = await client.post("/api/auth/register", json={"email": "analytics@example.com", "password": "pass123"})
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class TestAnalyticsFlow:
    async def test_get_analytics_for_url(self, client, app):
        token = await _register_and_get_token(client)

        # Shorten a URL
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/analytics"},
            headers=_auth(token),
        )
        short_code = resp.json()["short_code"]

        # Simulate clicks directly via repo (Celery not running in tests)
        click_repo = MongoClickRepository(app.state.db)
        for i in range(3):
            await click_repo.create(ClickEvent(short_code=short_code, ip=f"1.2.3.{i}"))

        # Also increment click_count on URL
        from src.infrastructure.repositories.mongo_url_repository import MongoURLRepository

        url_repo = MongoURLRepository(app.state.db)
        for _ in range(3):
            await url_repo.increment_click_count(short_code)

        # Get analytics
        resp = await client.get(f"/api/urls/{short_code}/stats", headers=_auth(token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_clicks"] == 3
        assert len(data["clicks"]) == 3

    async def test_analytics_denied_for_non_owner(self, client):
        # Register owner
        resp = await client.post("/api/auth/register", json={"email": "owner@example.com", "password": "pass123"})
        owner_token = resp.json()["access_token"]

        # Shorten
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/private"},
            headers=_auth(owner_token),
        )
        short_code = resp.json()["short_code"]

        # Register different user
        resp = await client.post("/api/auth/register", json={"email": "other@example.com", "password": "pass123"})
        other_token = resp.json()["access_token"]

        # Other user tries to see analytics
        resp = await client.get(f"/api/urls/{short_code}/stats", headers=_auth(other_token))
        assert resp.status_code == 403
