# Spec Delta: production-settings-hardening

## Purpose
Ensure production Django, Celery, Sentry, and logging settings are env-driven, type-safe, and bounded.

## ADDED Requirements

### Requirement: Production CORS and DEBUG settings must be valid
`Hayari/settings/production.py` MUST configure `CORS_ALLOWED_ORIGINS` (plural) and parse `DEBUG` as a boolean.

#### Scenario: String "False" in environment
- **WHEN** `DEBUG="False"` is set in `.env`
- **THEN** `settings.DEBUG` evaluates to Python `False` and `CORS_ALLOWED_ORIGINS` includes `https://web.hayari.app`

### Requirement: Celery soft time limit must be less than hard time limit
`CELERY_TASK_SOFT_TIME_LIMIT` MUST be strictly less than `CELERY_TASK_TIME_LIMIT`.

#### Scenario: Task exceeds soft time limit
- **WHEN** Celery configuration is loaded from `Hayari/settings/base.py`
- **THEN** `CELERY_TASK_SOFT_TIME_LIMIT` (e.g., `30`) is less than `CELERY_TASK_TIME_LIMIT` (e.g., `60`)

### Requirement: Gateway sandbox and Redis URL must be configurable via environment
`SANDBOX` and `REDIS_URL` MUST be read from environment variables with safe defaults.

#### Scenario: Production environment disables Zarinpal sandbox
- **WHEN** `ZARINPAL_SANDBOX=False` (or `SANDBOX=False`) is set in `.env`
- **THEN** `settings.SANDBOX` is `False`
