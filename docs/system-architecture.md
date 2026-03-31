# System Architecture

## Overview

Four-layer Clean Architecture. Dependency direction is strictly inward: API → Use Cases → Domain ← Infrastructure.

```
┌─────────────────────────────────────────────┐
│                   API Layer                  │  FastAPI routes, Pydantic schemas,
│         (src/api/)                           │  middleware, DI wiring
└────────────────────┬────────────────────────┘
                     │ calls
┌────────────────────▼────────────────────────┐
│               Use Cases Layer                │  Business logic, orchestrates
│         (src/use_cases/)                     │  domain entities + repo ABCs
└──────────┬─────────────────────┬────────────┘
           │ reads/writes        │ raises
┌──────────▼──────────┐  ┌──────▼──────────────┐
│    Domain Layer      │  │  Domain Exceptions   │
│  (src/domain/)       │  │  (exceptions.py)     │
│  Entities + ABCs     │  └─────────────────────┘
└──────────▲──────────┘
           │ implements
┌──────────┴──────────────────────────────────┐
│            Infrastructure Layer              │  Motor repos, Redis cache,
│         (src/infrastructure/)                │  Celery tasks, JWT, Base62
└─────────────────────────────────────────────┘
```

## Layers Detail

### Domain (`src/domain/`)

| Component | Responsibility |
|---|---|
| `URL` entity | Holds URL data, `validate()`, `is_expired` property |
| `User` entity | Holds user data, `validate()` |
| `ClickEvent` entity | Immutable record of a single redirect event |
| `URLRepository` ABC | `get_by_short_code`, `save`, `delete`, `list_by_user` |
| `UserRepository` ABC | `get_by_email`, `get_by_id`, `save` |
| `ClickRepository` ABC | `save`, `count_by_short_code`, `list_by_short_code` |
| `exceptions.py` | `DomainError` hierarchy (8 subclasses) |

### Use Cases (`src/use_cases/`)

| Use Case | Key Logic |
|---|---|
| `CreateShortURL` | Validate URL → check custom alias uniqueness → Redis INCR → Base62 encode → save + cache |
| `RedirectURL` | Cache lookup → DB fallback → check active+expired → fire Celery task → return long URL |
| `DeleteURL` | Auth ownership check → mark `is_active=False` → evict from Redis cache |
| `ListUserURLs` | Paginated query via repo; no cache |
| `RegisterUser` | Validate email format → check uniqueness → bcrypt hash → save |
| `LoginUser` | Lookup by email → bcrypt verify → issue JWT access + refresh pair |
| `RefreshToken` | Verify refresh JWT → check Redis revocation store → rotate tokens |
| `GetURLAnalytics` | Count + list clicks via `ClickRepository` |

### Infrastructure (`src/infrastructure/`)

| Module | Technology | Purpose |
|---|---|---|
| `mongo_url_repository.py` | Motor (async) | CRUD for `urls` collection |
| `mongo_user_repository.py` | Motor (async) | CRUD for `users` collection |
| `mongo_click_repository.py` | Motor (async) | Insert + aggregate `clicks` collection |
| `redis_cache_service.py` | redis-py async | URL cache, rate limit sorted sets, refresh token store |
| `jwt_handler.py` | PyJWT | Sign/verify HS256 tokens; Redis-backed refresh revocation |
| `base62_encoder.py` | Pure Python | `int → Base62` with shuffled alphabet |
| `celery_app.py` | Celery + Redis | Worker + Beat scheduler config |
| `tasks.py` | Celery | `track_click` (fire-and-forget) + `cleanup_expired_urls` (hourly Beat) |

## Data Flows

### Redirect Hot Path (cache hit)

```
Client GET /{code}
  → Rate limit middleware (Redis sorted set check)
  → url_routes.py handler
  → RedirectURL.execute(code)
      → RedisCacheService.get(code)          ← cache hit: sub-ms
      → Celery.delay(track_click, code, ip)  ← non-blocking
  → 302 Location: <long_url>
```

### Redirect Cold Path (cache miss)

```
RedirectURL.execute(code)
  → RedisCacheService.get(code)              ← miss
  → MongoURLRepository.get_by_short_code()   ← DB query (~1-5ms)
  → check is_active, is_expired
  → RedisCacheService.set(code, long_url)    ← populate cache
  → Celery.delay(track_click, code, ip)
→ 302 Location: <long_url>
```

### Shorten Flow

```
Client POST /api/urls/shorten  (JWT required)
  → JWT middleware validates access token
  → CreateShortURL.execute(long_url, user_id, custom_alias?, expires_at?)
      → URL.validate()
      → if custom_alias: repo.get_by_short_code() → raise DuplicateShortCodeError if taken
      → else: redis.incr("url_counter") → base62_encoder.encode(counter)
      → repo.save(url_entity)
      → cache.set(short_code, long_url)
  → 201 {"short_url": "http://host/abc123", ...}
```

### Auth Flow

```
POST /api/auth/register
  → RegisterUser: check email unique → bcrypt.hash → save User

POST /api/auth/login
  → LoginUser: lookup User → bcrypt.verify → JWTHandler.issue_pair()
  → returns {access_token (15m), refresh_token (7d)}

POST /api/auth/refresh
  → RefreshToken: verify refresh JWT → redis.exists(token) check (revocation)
  → JWTHandler.issue_pair() → redis.delete(old_refresh) → redis.set(new_refresh)
```

## MongoDB Schema

### `urls` collection

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | Auto |
| `short_code` | string | Unique index |
| `long_url` | string | |
| `user_id` | string | Index |
| `custom_alias` | string\|null | |
| `expires_at` | datetime\|null | TTL index (auto-delete) |
| `click_count` | int | Denormalized counter (updated by Celery) |
| `is_active` | bool | |
| `created_at` | datetime | |

### `users` collection

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | Auto |
| `email` | string | Unique index |
| `hashed_password` | string | bcrypt |
| `is_active` | bool | |
| `created_at` | datetime | |

### `clicks` collection

| Field | Type | Notes |
|---|---|---|
| `_id` | ObjectId | Auto |
| `short_code` | string | Compound index with `timestamp` |
| `ip_address` | string | |
| `user_agent` | string | |
| `timestamp` | datetime | Descending index |

### Indexes

```python
# urls
{"short_code": 1}           # unique=True
{"user_id": 1}
{"expires_at": 1}           # expireAfterSeconds=0 (MongoDB TTL)

# users
{"email": 1}                # unique=True

# clicks
{"short_code": 1, "timestamp": -1}
```

## Redis Usage Patterns

| Key Pattern | Type | TTL | Purpose |
|---|---|---|---|
| `url:{short_code}` | string | URL expires_at or 24h | Redirect cache |
| `url_counter` | integer | none | Atomic INCR for Base62 generation |
| `rate:{ip}` | sorted set | window_seconds | Sliding window rate limiter (score = timestamp) |
| `refresh:{token_jti}` | string | 7 days | Refresh token validity store; delete = revoke |

## Docker Services

| Service | Image | Role |
|---|---|---|
| `app` | project build | FastAPI + Uvicorn (port 8000) |
| `worker` | project build | Celery worker (click tracking) |
| `beat` | project build | Celery Beat (hourly URL cleanup) |
| `mongodb` | mongo:7 | Persistent data store (port 27017) |
| `redis` | redis:7-alpine | Cache + message broker (port 6379) |

All services share `shortener-net` bridge network. MongoDB data persisted via `mongo-data` named volume.

## Scalability Notes

- **Horizontal app scaling:** Add more `app` replicas behind a load balancer; all state is in MongoDB + Redis.
- **Redis INCR atomicity:** Guarantees unique counter increments even across multiple app instances.
- **Cache-first redirects:** The majority of traffic never hits MongoDB.
- **Async throughout:** Motor + redis-py async + `asyncio` event loop means a single process handles thousands of concurrent connections.
- **Celery workers:** Scale independently from the API; add more worker containers for high click volume.
