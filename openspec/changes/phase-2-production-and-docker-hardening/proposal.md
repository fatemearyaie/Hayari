# Proposal: Phase 2 — Production & Docker Hardening

## Why

Several configuration defects in settings, Celery, logging, and Docker expose the production deployment to silent failures and operational risks:
- `CORS_ALLOWED_ORIGIN` in `Hayari/settings/production.py` has a typo (missing plural `S`), so `https://web.hayari.app` is not configured.
- `DEBUG = config("DEBUG")` lacks `cast=bool`, risking `DEBUG=True` if `"False"` is passed as a string.
- `SANDBOX = True` and `REDIS_URL` are hardcoded in `Hayari/settings/base.py`.
- `CELERY_TASK_SOFT_TIME_LIMIT = 60` is greater than `CELERY_TASK_TIME_LIMIT = 30` (inverted limits).
- `entrypoint.sh` runs `makemigrations` inside production containers while `**/migrations/**` is ignored in `.gitignore`.
- `hayari_errors.log` uses an unbounded `FileHandler` and Sentry traces 100% of requests (`traces_sample_rate=1.0`).
- No `/health/` endpoint or Docker healthcheck exists for PostgreSQL/Redis readiness.

## What Changes

- Fix `CORS_ALLOWED_ORIGINS` and `DEBUG` boolean casting in `Hayari/settings/production.py` (and `local.py`).
- Parameterize `SANDBOX`, `REDIS_URL`, and `SENTRY_TRACES_SAMPLE_RATE` via `decouple.config`.
- Fix Celery soft/hard time limits (`30`s soft, `60`s hard) and switch file logging to `RotatingFileHandler`.
- Remove `makemigrations` from `entrypoint.sh`, stop ignoring migrations in `.gitignore`, and untrack `celerybeat-schedule`.
- Add a `/health/` endpoint checking DB and Redis connectivity, plus Docker `healthcheck`s in `docker-compose.yaml` and non-root/no-cache improvements in `Dockerfile`.

## Capabilities

### New Capabilities
- `production-settings-hardening`: Fix CORS, boolean `DEBUG` casting, env-driven `SANDBOX`/`REDIS_URL`, Celery time limits, and log rotation.
- `container-health-and-migrations`: Add `/health/` readiness endpoint, Docker healthchecks, non-root container user, and deterministic migration handling.

### Modified Capabilities
<!-- None -->

## Impact

- `Hayari/settings/base.py`
- `Hayari/settings/production.py`
- `Hayari/settings/local.py`
- `Hayari/urls.py`
- `entrypoint.sh`
- `Dockerfile`
- `docker-compose.yaml`
- `.gitignore`
