# Project Overview — Scalable URL Shortener

## Goal

High-throughput URL shortener targeting 100K+ req/s with full analytics and JWT auth. Built as a reference implementation of Clean Architecture + TDD in Python.

## Target Audience

- Developers learning Clean Architecture with FastAPI
- Teams evaluating scalable Python async stacks
- Engineers needing a production-ready URL shortener base

## Core Features

| Feature | Details |
|---|---|
| URL shortening | Base62 counter via Redis INCR — collision-free, ~6-char codes |
| Custom aliases | Alphanumeric, 3–20 chars, uniqueness enforced at domain level |
| URL expiration | Optional TTL; expired URLs return 410 Gone |
| Click analytics | Async tracking via Celery fire-and-forget; no redirect latency |
| JWT auth | Access token 15 min + refresh token 7 days (stored in Redis) |
| Rate limiting | Redis sliding window per client IP (default 100 req/60s) |
| Health check | GET /health — liveness probe for orchestrators |

## Tech Stack

| Layer | Technology |
|---|---|
| Runtime | Python 3.11 |
| Web framework | FastAPI (async) |
| Database | MongoDB 7 via Motor (async driver) |
| Cache / broker | Redis 7 (cache + Celery broker + rate limiter + refresh tokens) |
| Task queue | Celery 5 + Celery Beat (scheduled cleanup) |
| Auth | PyJWT + bcrypt |
| Containerization | Docker (multi-stage build) + Docker Compose |
| Testing | pytest + pytest-asyncio + httpx |
| Linting | ruff |

## Non-Functional Requirements

| Requirement | Target |
|---|---|
| Throughput | 100K+ req/s (horizontal scaling via Docker replicas) |
| Redirect latency | Sub-millisecond on cache hit |
| Test coverage | ≥ 90% (enforced by `coverage.fail_under`) |
| Short code collision | Zero (Redis INCR counter is atomic) |
| Auth security | bcrypt hashed passwords; HS256 JWT; refresh tokens revocable |

## Version

Current: **v0.1.0** — feature-complete, 120 tests, 92.37% coverage, lint clean.
