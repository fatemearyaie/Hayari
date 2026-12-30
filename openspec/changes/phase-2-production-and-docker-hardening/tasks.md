# Tasks: Phase 2 — Production & Docker Hardening

## 1. Settings & Logging Hardening

- [ ] 1.1 Fix `CORS_ALLOWED_ORIGINS` and `DEBUG = config("DEBUG", default=False, cast=bool)` in `Hayari/settings/production.py` (and `local.py`).
- [ ] 1.2 Make `SANDBOX`, `REDIS_URL`, and `SENTRY_TRACES_SAMPLE_RATE` (default `0.1`) configurable via `.env`.
- [ ] 1.3 Fix Celery timeouts (`SOFT_TIME_LIMIT = 30`, `TIME_LIMIT = 60`) and switch `hayari_errors.log` to `RotatingFileHandler`.

## 2. Docker & Migration Hygiene

- [ ] 2.1 Remove `makemigrations` from `entrypoint.sh`, remove `**/migrations/**` from `.gitignore`, and untrack `celerybeat-schedule` (`git rm --cached`).
- [ ] 2.2 Update `Dockerfile` to use `pip install --no-cache-dir` and run as a non-root user.
- [ ] 2.3 Add `healthcheck` definitions to `db`, `redis`, and `django` in `docker-compose.yaml`.

## 3. Health Check Endpoint & Tests

- [ ] 3.1 Add `GET /health/` view and route in `Hayari/urls.py` checking Postgres and Redis.
- [ ] 3.2 Add unit tests for `/health/` (200 healthy, 503 degraded) and verify `pytest` passes.
