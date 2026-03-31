# Project Roadmap

## Current Status: v0.1.0 — Complete

All v0.1.0 milestone items are shipped, tested, and lint-clean.

| Area | Status |
|---|---|
| Clean Architecture scaffolding | Done |
| Domain entities + ABCs | Done |
| All 8 use cases | Done |
| MongoDB repositories (Motor) | Done |
| Redis cache service | Done |
| Celery click tracking + Beat cleanup | Done |
| JWT auth (access + refresh) | Done |
| Rate limiting (sliding window) | Done |
| FastAPI routes + Pydantic schemas | Done |
| Middleware (CORS, error handling) | Done |
| Docker + Docker Compose | Done |
| Unit tests (60 tests) | Done |
| Integration tests (40 tests) | Done |
| e2e tests (20 tests) | Done |
| Coverage ≥ 90% (92.37%) | Done |
| Lint clean (ruff) | Done |

---

## v0.2.0 — Observability & Operations

| Feature | Priority | Notes |
|---|---|---|
| Structured JSON logging (structlog) | High | Correlate request IDs across services |
| Prometheus metrics endpoint | High | Request rate, latency histograms, cache hit ratio |
| Grafana dashboard | Medium | Pre-built dashboard for core metrics |
| Sentry error tracking | Medium | Capture unhandled exceptions in prod |
| Celery Flower monitoring UI | Low | Task queue visibility |

---

## v0.3.0 — Performance & Scale

| Feature | Priority | Notes |
|---|---|---|
| Redis cluster support | High | Horizontal Redis scaling |
| Connection pooling tuning | High | Motor + redis-py pool size configs |
| Response caching headers | Medium | `Cache-Control` on redirect responses |
| Bulk URL creation endpoint | Medium | POST /api/urls/bulk (up to 100 URLs) |
| Read replica routing | Low | Separate read/write MongoDB connections |

---

## v0.4.0 — Feature Enhancements

| Feature | Priority | Notes |
|---|---|---|
| QR code generation | Medium | Return QR PNG on shorten |
| URL preview endpoint | Medium | GET /{code}/preview — show destination before redirect |
| Click geo-analytics | Medium | IP → country lookup (MaxMind or ip-api) |
| URL tagging / grouping | Low | User-defined tags for URL organisation |
| Admin API | Low | Superuser endpoints for URL/user management |
| Webhook on click | Low | POST callback to user-configured URL on redirect |

---

## v1.0.0 — Production Hardening

| Item | Notes |
|---|---|
| HTTPS / TLS termination guide | Nginx or Traefik reverse proxy setup |
| Secrets management | HashiCorp Vault or AWS Secrets Manager integration |
| CI/CD pipeline | GitHub Actions: lint → test → build → push image |
| Kubernetes manifests | Deployment, Service, HPA for app + worker |
| Load testing suite | Locust scripts targeting 100K req/s |
| Security audit | OWASP Top 10 review; tighten CORS origins |
| API versioning | `/api/v1/` prefix; deprecation strategy |
| SLO definition | 99.9% uptime, p99 redirect < 10ms |

---

## Backlog (Unscheduled)

- OAuth2 social login (Google, GitHub)
- Link-in-bio pages (multiple URLs under one profile)
- A/B testing redirects (split traffic between two targets)
- SDK / client libraries (Python, JS)
- Multi-tenancy / team workspaces
