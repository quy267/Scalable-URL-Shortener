# Scalable URL Shortener

High-throughput URL shortener targeting 100K+ req/s. Built with Python 3.11, FastAPI, MongoDB, Redis, and Celery using Clean Architecture and TDD.

**v0.1.0** — 120 tests · 92.37% coverage · lint clean

---

## Quick Start

```bash
# 1. Clone and configure
git clone <repo-url>
cd Scalable-URL-Shortener
cp .env.example .env          # edit JWT_SECRET and BASE_URL

# 2. Start all services
docker compose up --build -d

# 3. Verify
curl http://localhost:8000/health
# {"status": "ok"}
```

API docs: http://localhost:8000/docs

---

## Architecture

```
Client
  │
  ▼
┌─────────────────────────────────────────┐
│           FastAPI (port 8000)            │
│  routes · schemas · middleware · DI     │
└────────────────┬────────────────────────┘
                 │
        ┌────────▼────────┐
        │   Use Cases      │  Business logic
        │  (8 use cases)   │  Pure Python, no framework
        └────────┬─────────┘
                 │
    ┌────────────▼────────────┐
    │      Domain Layer        │  Entities + repo ABCs
    │  URL · User · ClickEvent │  No external deps
    └────────────▲────────────┘
                 │ implements
    ┌────────────┴────────────────────────────────────────┐
    │                 Infrastructure                        │
    │  MongoDB (Motor) · Redis (cache+rate limit+tokens)   │
    │  Celery (click tracking) · JWT · Base62 encoder      │
    └──────────────────────────────────────────────────────┘
```

### Key Design Decisions

| Decision | Rationale |
|---|---|
| Redis INCR → Base62 | Atomic counter = zero collision risk across instances |
| Cache-first redirects | Sub-ms latency on hot paths; MongoDB only on cold miss |
| Celery fire-and-forget | Click tracking never blocks the 302 redirect response |
| JWT access (15m) + refresh (7d) | Short-lived access; refresh tokens revocable via Redis delete |
| Sliding window rate limit | Per-IP via Redis sorted sets; fair and accurate |

---

## API Reference

### Auth

| Method | Endpoint | Auth | Status | Description |
|---|---|---|---|---|
| POST | `/api/auth/register` | — | 201 | Create account |
| POST | `/api/auth/login` | — | 200 | Get JWT token pair |
| POST | `/api/auth/refresh` | — | 200 | Rotate refresh token |

### URLs

| Method | Endpoint | Auth | Status | Description |
|---|---|---|---|---|
| POST | `/api/urls/shorten` | JWT | 201 | Create short URL |
| GET | `/{short_code}` | — | 302 | Redirect to long URL |
| GET | `/api/urls/` | JWT | 200 | List user's URLs |
| DELETE | `/api/urls/{short_code}` | JWT | 204 | Deactivate URL |
| GET | `/api/urls/{short_code}/stats` | JWT | 200 | Click analytics |

### System

| Method | Endpoint | Status | Description |
|---|---|---|---|
| GET | `/health` | 200 | Liveness probe |

### Example: Shorten a URL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Shorten
curl -X POST http://localhost:8000/api/urls/shorten \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://example.com/very/long/path"}'

# Redirect (follow with -L)
curl -L http://localhost:8000/abc123
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web framework | FastAPI (async) |
| Database | MongoDB 7 via Motor |
| Cache / broker | Redis 7 |
| Task queue | Celery 5 + Beat |
| Auth | PyJWT + bcrypt |
| Containerization | Docker + Docker Compose |
| Testing | pytest + pytest-asyncio + httpx |
| Linting | ruff |

---

## Running Tests

```bash
# All tests via Docker (isolated services)
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit

# Locally (requires running MongoDB + Redis)
pytest -m unit                               # unit tests only
pytest -m integration                        # integration tests
pytest -m e2e                                # end-to-end tests
pytest --cov=src --cov-report=term-missing   # with coverage report
```

```bash
# Lint
ruff check src/ tests/
ruff format --check src/ tests/
```

---

## Project Structure

```
src/
├── domain/          # Entities, repo ABCs, exceptions (no external deps)
├── use_cases/       # One file per use case; depends on domain ABCs only
├── infrastructure/  # MongoDB repos, Redis cache, Celery, JWT, Base62
├── api/             # FastAPI routes, Pydantic schemas, middleware, DI
├── config.py        # Pydantic Settings from env vars
└── main.py          # App factory + lifespan
tests/
├── unit/            # Mocked repos, entity validation
├── integration/     # Real MongoDB + Redis
└── e2e/             # Full HTTP flows
```

See [`docs/`](docs/) for full documentation:
- [Project Overview](docs/project-overview-pdr.md)
- [Codebase Summary](docs/codebase-summary.md)
- [System Architecture](docs/system-architecture.md)
- [Code Standards](docs/code-standards.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Project Roadmap](docs/project-roadmap.md)
