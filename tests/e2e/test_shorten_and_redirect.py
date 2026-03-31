"""E2E tests for the full shorten → redirect flow."""



async def _register_and_get_token(client) -> str:
    """Helper: register a user and return access token."""
    resp = await client.post("/api/auth/register", json={"email": "url-test@example.com", "password": "pass123"})
    return resp.json()["access_token"]


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class TestShortenAndRedirect:
    async def test_shorten_and_redirect(self, client):
        token = await _register_and_get_token(client)

        # Shorten
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/page"},
            headers=_auth_header(token),
        )
        assert resp.status_code == 201
        data = resp.json()
        assert "short_code" in data
        short_code = data["short_code"]

        # Redirect
        resp = await client.get(f"/{short_code}", follow_redirects=False)
        assert resp.status_code == 302
        assert resp.headers["location"] == "https://example.com/page"

    async def test_shorten_with_custom_alias(self, client):
        token = await _register_and_get_token(client)

        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/custom", "custom_alias": "myalias"},
            headers=_auth_header(token),
        )
        assert resp.status_code == 201
        assert resp.json()["short_code"] == "myalias"

        # Redirect works
        resp = await client.get("/myalias", follow_redirects=False)
        assert resp.status_code == 302

    async def test_duplicate_custom_alias_rejected(self, client):
        token = await _register_and_get_token(client)

        await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/a", "custom_alias": "taken1"},
            headers=_auth_header(token),
        )
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/b", "custom_alias": "taken1"},
            headers=_auth_header(token),
        )
        assert resp.status_code == 409

    async def test_redirect_nonexistent_returns_404(self, client):
        resp = await client.get("/nonexistent", follow_redirects=False)
        assert resp.status_code == 404

    async def test_delete_url(self, client):
        token = await _register_and_get_token(client)

        # Shorten
        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/delete-me"},
            headers=_auth_header(token),
        )
        short_code = resp.json()["short_code"]

        # Delete
        resp = await client.delete(f"/api/urls/{short_code}", headers=_auth_header(token))
        assert resp.status_code == 204

        # Redirect should now fail
        resp = await client.get(f"/{short_code}", follow_redirects=False)
        assert resp.status_code == 404

    async def test_list_user_urls(self, client):
        token = await _register_and_get_token(client)

        # Create 2 URLs
        for i in range(2):
            await client.post(
                "/api/urls/shorten",
                json={"long_url": f"https://example.com/list{i}"},
                headers=_auth_header(token),
            )

        resp = await client.get("/api/urls/", headers=_auth_header(token))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["urls"]) == 2

    async def test_shorten_requires_auth(self, client):
        resp = await client.post("/api/urls/shorten", json={"long_url": "https://example.com"})
        assert resp.status_code in (401, 403)
