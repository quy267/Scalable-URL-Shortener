"""E2E tests for error handling consistency."""


class TestErrorHandling:
    async def test_nonexistent_short_code_404(self, client):
        resp = await client.get("/doesnotexist", follow_redirects=False)
        assert resp.status_code == 404
        assert "detail" in resp.json()

    async def test_invalid_jwt_401(self, client):
        resp = await client.get("/api/urls/", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401

    async def test_malformed_body_422(self, client):
        resp = await client.post("/api/auth/register", json={"email": "not-valid"})
        assert resp.status_code == 422

    async def test_health_check(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["mongodb"] == "ok"
        assert data["redis"] == "ok"

    async def test_duplicate_custom_alias_409(self, client):
        # Register
        resp = await client.post("/api/auth/register", json={"email": "err@example.com", "password": "pass123"})
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Create first
        await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/a", "custom_alias": "conflict"},
            headers=headers,
        )

        # Duplicate
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/b", "custom_alias": "conflict"},
            headers=headers,
        )
        assert resp.status_code == 409
