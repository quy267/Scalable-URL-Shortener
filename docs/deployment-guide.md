# Deployment Guide

## Prerequisites

- Docker ≥ 24 and Docker Compose v2
- Python 3.11+ (for local dev without Docker)
- `make` (optional, for convenience commands)

---

## Environment Variables

Copy `.env.example` to `.env` before running anything.

```bash
cp .env.example .env
```

| Variable | Default | Required | Notes |
|---|---|---|---|
| `MONGO_URI` | `mongodb://mongodb:27017` | Yes | Docker service name used inside compose |
| `MONGO_DB_NAME` | `url_shortener` | Yes | |
| `REDIS_URL` | `redis://redis:6379/0` | Yes | DB 0 for app cache |
| `JWT_SECRET` | `change-me-in-production` | Yes | **Min 32 chars in prod** |
| `JWT_ALGORITHM` | `HS256` | No | |
| `JWT_ACCESS_EXPIRE_MINUTES` | `15` | No | |
| `JWT_REFRESH_EXPIRE_DAYS` | `7` | No | |
| `CELERY_BROKER_URL` | `redis://redis:6379/1` | Yes | DB 1 keeps broker separate |
| `CELERY_RESULT_BACKEND` | `redis://redis:6379/1` | Yes | |
| `BASE_URL` | `http://localhost:8000` | Yes | Used to build short URLs in responses |
| `SHORT_CODE_LENGTH` | `6` | No | Min generated code length |
| `RATE_LIMIT_REQUESTS` | `100` | No | Max requests per window |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` | No | Sliding window duration |

**Production checklist:**
- Set `JWT_SECRET` to a cryptographically random 32+ char string
- Set `BASE_URL` to your public domain (`https://short.example.com`)
- Restrict `CORS allow_origins` in `src/api/middleware.py` to your frontend domain
- Use MongoDB Atlas or a managed Redis for persistence

---

## Running with Docker Compose (recommended)

### Start all services

```bash
docker compose up --build -d
```

Services started: `app` (port 8000), `worker`, `beat`, `mongodb` (port 27017), `redis` (port 6379).

### Check health

```bash
curl http://localhost:8000/health
# {"status": "ok"}
```

### View logs

```bash
docker compose logs -f app
docker compose logs -f worker
```

### Stop

```bash
docker compose down
# To also remove volumes (wipes MongoDB data):
docker compose down -v
```

---

## Running Locally (without Docker)

### 1. Install dependencies

```bash
pip install -e ".[dev]"
```

### 2. Start MongoDB and Redis

```bash
# Minimal compose — infrastructure only
docker compose up -d mongodb redis
```

### 3. Set env vars for local services

```bash
export MONGO_URI=mongodb://localhost:27017
export REDIS_URL=redis://localhost:6379/0
export CELERY_BROKER_URL=redis://localhost:6379/1
export CELERY_RESULT_BACKEND=redis://localhost:6379/1
export JWT_SECRET=local-dev-secret-32-bytes-minimum
export BASE_URL=http://localhost:8000
```

### 4. Start the API

```bash
uvicorn src.main:app --reload --port 8000
```

### 5. Start the Celery worker (separate terminal)

```bash
celery -A src.infrastructure.celery.celery_app worker --loglevel=info
```

### 6. Start Celery Beat (separate terminal)

```bash
celery -A src.infrastructure.celery.celery_app beat --loglevel=info
```

---

## Running Tests

### All tests (requires running MongoDB + Redis)

Use the dedicated test compose file which brings up isolated infrastructure:

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

### Run locally against local services

```bash
# Unit tests only (no external services needed)
pytest -m unit

# Integration tests (needs MongoDB + Redis)
pytest -m integration

# e2e tests (needs full stack)
pytest -m e2e

# All tests with coverage report
pytest --cov=src --cov-report=term-missing

# Full suite with coverage enforcement (fail < 90%)
pytest --cov=src --cov-fail-under=90
```

### Linting

```bash
ruff check src/ tests/
ruff format --check src/ tests/

# Auto-fix
ruff check --fix src/ tests/
ruff format src/ tests/
```

---

## API Documentation

Interactive docs available at runtime:

| URL | Description |
|---|---|
| `http://localhost:8000/docs` | Swagger UI |
| `http://localhost:8000/redoc` | ReDoc |
| `http://localhost:8000/openapi.json` | OpenAPI JSON schema |

---

## Production Deployment Notes

### Multi-instance scaling

The app is stateless — scale `app` replicas behind a load balancer (Nginx, Traefik, AWS ALB). All state lives in MongoDB and Redis.

```bash
docker compose up -d --scale app=4
```

### Docker image

The `Dockerfile` uses a multi-stage build:
1. **builder** — installs Python dependencies
2. **runtime** — copies only site-packages + `src/`; no build tools in final image

Final image is ~150MB based on `python:3.11-slim`.

### MongoDB indexes

Indexes are created automatically on startup via `create_indexes()` in `src/infrastructure/database/mongodb_client.py`. Safe to call repeatedly (idempotent).

### Celery Beat persistence

By default Celery Beat stores its schedule in memory. For production, configure a persistent scheduler:

```bash
celery -A src.infrastructure.celery.celery_app beat \
  --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

Or use the default file-based scheduler with a mounted volume for the `celerybeat-schedule` file.
