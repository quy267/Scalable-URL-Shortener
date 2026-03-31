"""E2E tests for rate limiting middleware."""


class TestRateLimiting:
    async def test_rate_limit_blocks_after_threshold(self, client, app):
        # Set very low rate limit for testing
        app.state.settings.rate_limit_requests = 5
        app.state.settings.rate_limit_window_seconds = 60

        # Send requests up to and beyond limit
        for i in range(6):
            resp = await client.get("/health")

        # The 7th request should be blocked
        resp = await client.get("/health")
        # Note: health endpoint skips rate limiting, so test with another endpoint
        # Reset and test with a non-health endpoint
        app.state.settings.rate_limit_requests = 3

        for i in range(5):
            resp = await client.get("/nonexistent", follow_redirects=False)

        # Should eventually get 429
        blocked = False
        for i in range(5):
            resp = await client.get("/nonexistent", follow_redirects=False)
            if resp.status_code == 429:
                blocked = True
                assert "Retry-After" in resp.headers
                break

        assert blocked, "Rate limiter should have blocked requests"

        # Reset for other tests
        app.state.settings.rate_limit_requests = 100
