# Design: Phase 2 — Production & Docker Hardening

## Context

`Hayari` runs in Docker Compose with `db` (Postgres 15), `redis` (7.2-alpine), `django` (Gunicorn + Uvicorn), `celery`, and `celery-beat`.

## Goals / Non-Goals

**Goals:**
- Eliminate silent production misconfigurations (`CORS_ALLOWED_ORIGIN`, `DEBUG` string truthiness, `SANDBOX=True`).
- Bound log file growth and Sentry trace volume.
- Make container startup deterministic and observable via `/health/`.

**Non-Goals:**
- Migrating away from Docker Compose to Kubernetes.

## Decisions

1. **Health Endpoint**: Implement a lightweight Django view at `/health/` executing `SELECT 1` on `default` DB connection and `cache.get` / `redis.ping()` on Redis, exempt from auth/throttling.
2. **Migrations in Git**: Remove `**/migrations/**` from `.gitignore` and generate/commit initial migrations so `entrypoint.sh` only runs `migrate --noinput`.
3. **Log Rotation**: Use `logging.handlers.RotatingFileHandler` (`maxBytes=10MB`, `backupCount=5`) in `Hayari/settings/base.py`.

## Risks / Trade-offs

- Committing migrations requires ensuring existing production DB migration state matches the committed migration graph before deploying.
