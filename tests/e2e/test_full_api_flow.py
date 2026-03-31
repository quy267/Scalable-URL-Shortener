"""E2E test: complete user journey through the API."""


async def _auth(client, email="journey@example.com") -> str:
    resp = await client.post("/api/auth/register", json={"email": email, "password": "pass123"})
    return resp.json()["access_token"]


class TestFullAPIFlow:
    async def test_complete_user_journey(self, client):
        # 1. Register
        resp = await client.post("/api/auth/register", json={"email": "full@example.com", "password": "pass123"})
        assert resp.status_code == 201
        tokens = resp.json()
        access = tokens["access_token"]
        refresh = tokens["refresh_token"]
        headers = {"Authorization": f"Bearer {access}"}

        # 2. Shorten 3 URLs (1 custom, 1 with expiry, 1 auto)
        resp = await client.post("/api/urls/shorten", json={"long_url": "https://example.com/auto"}, headers=headers)
        assert resp.status_code == 201
        auto_code = resp.json()["short_code"]

        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/custom", "custom_alias": "mycustom"},
            headers=headers,
        )
        assert resp.status_code == 201

        resp = await client.post(
            "/api/urls/shorten",
            json={"long_url": "https://example.com/expiry", "expires_in_hours": 24},
            headers=headers,
        )
        assert resp.status_code == 201

        # 3. Redirect all
        for code in [auto_code, "mycustom"]:
            resp = await client.get(f"/{code}", follow_redirects=False)
            assert resp.status_code == 302

        # 4. List user's URLs
        resp = await client.get("/api/urls/", headers=headers)
        assert resp.status_code == 200
        assert len(resp.json()["urls"]) == 3

        # 5. Check analytics
        resp = await client.get(f"/api/urls/{auto_code}/stats", headers=headers)
        assert resp.status_code == 200

        # 6. Delete one
        resp = await client.delete(f"/api/urls/{auto_code}", headers=headers)
        assert resp.status_code == 204

        # 7. Verify deleted returns 404
        resp = await client.get(f"/{auto_code}", follow_redirects=False)
        assert resp.status_code == 404

        # 8. Refresh token
        resp = await client.post("/api/auth/refresh", json={"refresh_token": refresh})
        assert resp.status_code == 200
        new_access = resp.json()["access_token"]

        # 9. Use new token
        resp = await client.get("/api/urls/", headers={"Authorization": f"Bearer {new_access}"})
        assert resp.status_code == 200
