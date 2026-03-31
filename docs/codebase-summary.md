# Codebase Summary

## Directory Structure

```
Scalable-URL-Shortener/
├── src/
│   ├── main.py                          # App factory, lifespan (DB/Redis connect)
│   ├── config.py                        # Pydantic Settings from env vars
│   ├── domain/
│   │   ├── entities/
│   │   │   ├── url.py                   # URL dataclass + validation + is_expired
│   │   │   ├── user.py                  # User dataclass + validation
│   │   │   └── click_event.py           # ClickEvent dataclass (short_code, ip, ts)
│   │   ├── repositories/
│   │   │   ├── url_repository.py        # ABC: get/save/delete/list URL
│   │   │   ├── user_repository.py       # ABC: get/save User by email/id
│   │   │   └── click_repository.py      # ABC: save/count/list ClickEvent
│   │   └── exceptions.py                # Domain exception hierarchy
│   ├── use_cases/
│   │   ├── create_short_url.py          # Validate + generate/assign code + cache
│   │   ├── redirect_url.py              # Cache-first lookup + fire click task
│   │   ├── delete_url.py                # Auth check + deactivate + evict cache
│   │   ├── list_user_urls.py            # Paginated URL list for user
│   │   ├── register_user.py             # Email uniqueness + bcrypt hash
│   │   ├── login_user.py                # Verify password + issue JWT pair
│   │   ├── refresh_token.py             # Validate refresh token + rotate
│   │   └── get_url_analytics.py         # Aggregate click stats for URL
│   ├── infrastructure/
│   │   ├── database/
│   │   │   ├── mongodb_client.py        # AsyncIOMotorClient + create_indexes()
│   │   │   └── redis_client.py          # aioredis connection factory
│   │   ├── repositories/
│   │   │   ├── mongo_url_repository.py  # Motor impl of URLRepository ABC
│   │   │   ├── mongo_user_repository.py # Motor impl of UserRepository ABC
│   │   │   └── mongo_click_repository.py# Motor impl of ClickRepository ABC
│   │   ├── cache/
│   │   │   └── redis_cache_service.py   # get/set/delete URL cache + rate limit
│   │   ├── celery/
│   │   │   ├── celery_app.py            # Celery app config (Redis broker)
│   │   │   └── tasks.py                 # track_click task + cleanup_expired task
│   │   ├── auth/
│   │   │   └── jwt_handler.py           # Issue/verify access+refresh JWT tokens
│   │   └── encoding/
│   │       └── base62_encoder.py        # int→Base62 with shuffled alphabet
│   └── api/
│       ├── routes/
│       │   ├── auth_routes.py           # /api/auth/* (register, login, refresh)
│       │   ├── url_routes.py            # /api/urls/* + /{short_code} redirect
│       │   ├── analytics_routes.py      # /api/urls/{short_code}/stats
│       │   └── health_routes.py         # GET /health
│       ├── schemas/
│       │   ├── auth_schemas.py          # RegisterRequest, LoginResponse, TokenPair
│       │   ├── url_schemas.py           # ShortenRequest, URLResponse
│       │   └── analytics_schemas.py     # AnalyticsResponse, ClickSummary
│       ├── dependencies.py              # FastAPI Depends: repos, cache, use cases
│       └── middleware.py                # Rate limiting + CORS + domain error→HTTP
├── tests/
│   ├── conftest.py                      # Shared fixtures (test client, mock repos)
│   ├── unit/
│   │   ├── domain/                      # Entity validation tests
│   │   ├── infrastructure/              # Base62 encoder tests
│   │   └── use_cases/                   # Use case tests with mocked repos
│   ├── integration/
│   │   ├── test_mongo_repos.py          # Real MongoDB CRUD tests
│   │   ├── test_redis_cache.py          # Real Redis cache + rate limit tests
│   │   ├── test_auth_flow.py            # Full auth lifecycle (register→login→refresh)
│   │   └── test_analytics_flow.py       # Click tracking end-to-end
│   └── e2e/
│       ├── test_full_api_flow.py        # Shorten + redirect + stats
│       ├── test_rate_limiting.py        # Rate limit enforcement
│       └── test_error_handling.py       # 404/410/409/403 responses
├── Dockerfile                           # Multi-stage build (builder + runtime)
├── docker-compose.yml                   # app, worker, beat, mongodb, redis
├── docker-compose.test.yml              # Isolated test services
├── pyproject.toml                       # Dependencies, pytest config, ruff, coverage
└── .env.example                         # All required environment variables
```

## Key Modules

### Domain Layer (`src/domain/`)

Pure Python — no framework imports. Three entities (`URL`, `User`, `ClickEvent`) with built-in `validate()` methods. Repository ABCs define the interface without coupling to any DB driver. All domain errors extend `DomainError`.

### Use Cases (`src/use_cases/`)

Each file = one use case class with a single `execute()` async method. Depends only on repository ABCs and infrastructure service interfaces — fully testable with mocks. No FastAPI or MongoDB imports.

### Infrastructure (`src/infrastructure/`)

Concrete implementations injected at runtime via `api/dependencies.py`:
- Motor-backed repository implementations
- Redis cache service (URL cache + sliding window rate limit)
- Celery tasks for async click tracking and scheduled cleanup
- JWT handler (issue/verify/revoke tokens)
- Base62 encoder (shuffled alphabet for reduced guessability)

### API Layer (`src/api/`)

FastAPI routers with Pydantic schemas for I/O validation. `dependencies.py` wires use cases with concrete repos via `Request.app.state`. `middleware.py` handles CORS, rate limiting, and maps domain exceptions to HTTP status codes.

## Data Flow Summary

```
Request → FastAPI Route
        → Depends() injects use case with concrete repos
        → Use case calls repo ABCs + cache service
        → Domain entity validates business rules
        → Response schema serializes output
```

For redirects: cache is checked first; DB only queried on cache miss. Click tracking is fired as a Celery task and does not block the 302 response.
