# Code Standards

## Python Conventions

- **Python version:** 3.11+ (uses `match`, `tomllib`, modern typing)
- **Line length:** 120 chars (ruff enforced)
- **Imports:** stdlib → third-party → local; sorted by ruff (`I` rules)
- **Type hints:** required on all public function signatures
- **Docstrings:** one-line summary on every module, class, and public method
- **Dataclasses:** use `@dataclass` for domain entities; avoid mutable defaults (use `field(default_factory=...)`)
- **Async:** all I/O-bound functions are `async def`; never `time.sleep()` in async context

## Naming

| Kind | Convention | Example |
|---|---|---|
| Files | kebab-case | `mongo_url_repository.py` |
| Classes | PascalCase | `MongoURLRepository` |
| Functions / methods | snake_case | `get_by_short_code` |
| Constants | UPPER_SNAKE | `EXCEPTION_STATUS_MAP` |
| Pydantic models | PascalCase + suffix | `ShortenRequest`, `URLResponse` |
| Use case classes | PascalCase verb+noun | `CreateShortURL`, `RedirectURL` |

## Clean Architecture Rules

1. **No upward imports** — domain never imports from use_cases, infrastructure, or api.
2. **No framework imports in domain** — entities and repo ABCs are plain Python.
3. **Use cases depend on ABCs only** — never import Motor, Redis, or FastAPI inside `use_cases/`.
4. **Infrastructure implements ABCs** — concrete repos inherit from domain ABCs.
5. **Dependency injection at API layer** — `api/dependencies.py` is the only place where concrete classes are wired together.
6. **One use case per file** — keeps files under 200 lines and makes intent obvious.

## File Size Limit

Keep every code file under **200 lines**. If a file grows beyond that:
- Extract helper functions into a `*_helpers.py` or `*_utils.py` sibling
- Split route handlers into separate router files
- Move schema definitions to dedicated `*_schemas.py` files

## Error Handling

- Raise domain-specific exceptions (`URLNotFoundError`, `DuplicateEmailError`, etc.) from use cases — never raw `ValueError` in production paths.
- `middleware.py` maps every `DomainError` subclass to the correct HTTP status via `EXCEPTION_STATUS_MAP`.
- Wrap all infrastructure calls (Motor, Redis) in `try/except` and re-raise as domain exceptions or log + swallow (for non-critical paths like rate limiting).

## Security Standards

- Passwords hashed with `bcrypt` (never store plaintext).
- JWT signed with `HS256`; secret loaded from env var (`JWT_SECRET`); minimum 32 bytes in production.
- Refresh tokens stored in Redis with TTL; revocation = delete from Redis.
- Rate limiting applied per client IP via Redis sliding window sorted sets.
- `custom_alias` validated as alphanumeric only — prevents injection via short codes.
- CORS configured in middleware; tighten `allow_origins` for production.

## Testing Strategy

### Pyramid

```
e2e (10%)       — Full HTTP flows via TestClient + real services
integration (30%) — Real MongoDB + Redis; test repo impls and service wiring
unit (60%)      — Mocked repos; test use case logic and entity validation
```

### Rules

- **Unit tests** use `unittest.mock.AsyncMock` — no external services.
- **Integration tests** require running MongoDB + Redis (use `docker-compose.test.yml`).
- **e2e tests** spin up the full FastAPI app via `httpx.AsyncClient`.
- All async tests use `@pytest.mark.asyncio` (configured via `asyncio_mode = "auto"`).
- Coverage threshold: **90%** (`coverage.fail_under = 90` in `pyproject.toml`).
- Markers: `unit`, `integration`, `e2e` — tag every test with the appropriate marker.
- **No mocks in integration/e2e** — real data, real connections, real assertions.

### Test File Naming

| Test type | Location | Example |
|---|---|---|
| Unit — entity | `tests/unit/domain/` | `test_url_entity_validation.py` |
| Unit — use case | `tests/unit/use_cases/` | `test_create_short_url_use_case.py` |
| Integration | `tests/integration/` | `test_mongo_url_repository.py` |
| e2e | `tests/e2e/` | `test_shorten_and_redirect_flow.py` |

## Linting

Run before every commit:

```bash
ruff check src/ tests/
ruff format --check src/ tests/
```

Fix auto-fixable issues:

```bash
ruff check --fix src/ tests/
ruff format src/ tests/
```
