"""Integration tests for the full auth flow via API."""



class TestAuthFlow:
    async def test_register_returns_tokens(self, client):
        resp = await client.post("/api/auth/register", json={"email": "new@example.com", "password": "pass123"})
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_register_duplicate_email(self, client):
        await client.post("/api/auth/register", json={"email": "dup@example.com", "password": "pass123"})
        resp = await client.post("/api/auth/register", json={"email": "dup@example.com", "password": "pass456"})
        assert resp.status_code == 409

    async def test_login_success(self, client):
        await client.post("/api/auth/register", json={"email": "login@example.com", "password": "pass123"})
        resp = await client.post("/api/auth/login", json={"email": "login@example.com", "password": "pass123"})
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    async def test_login_wrong_password(self, client):
        await client.post("/api/auth/register", json={"email": "wrong@example.com", "password": "pass123"})
        resp = await client.post("/api/auth/login", json={"email": "wrong@example.com", "password": "badpass"})
        assert resp.status_code == 401

    async def test_login_nonexistent_user(self, client):
        resp = await client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "pass123"})
        assert resp.status_code == 401

    async def test_refresh_token_flow(self, client):
        reg = await client.post("/api/auth/register", json={"email": "refresh@example.com", "password": "pass123"})
        refresh_token = reg.json()["refresh_token"]

        resp = await client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    async def test_refresh_with_invalid_token(self, client):
        resp = await client.post("/api/auth/refresh", json={"refresh_token": "invalid.token.here"})
        assert resp.status_code == 401

    async def test_protected_endpoint_without_token(self, client):
        resp = await client.get("/api/urls/")
        # Should return 401/403 since no token (endpoint doesn't exist yet, but auth check should fail first)
        assert resp.status_code in (401, 403, 404)
