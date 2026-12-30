# Proposal: Phase 3 — API Documentation, Dependency Cleanup & CI/CD

## Why

Once security bugs and production settings are stabilized, developer velocity and code quality can be significantly improved by:
- Exposing live OpenAPI 3 / Swagger documentation for all five DRF modules (`Users`, `Funds`, `Ads`, `Notification`, `Lottery`).
- Cleaning up `requirements.txt` (removing duplicate `requests`, overlapping `psycopg`/`decouple` packages, and pinning versions).
- Adding automated CI checks (GitHub Actions) for tests, linting, and migration drift.

## What Changes

- Integrate `drf-spectacular` into `Hayari/settings/base.py` and `Hayari/urls.py` (`/api/schema/`, `/api/schema/swagger-ui/`, `/api/schema/redoc/`).
- Deduplicate and pin dependencies in `requirements.txt`.
- Add `.github/workflows/ci.yml` to run `ruff`, `python manage.py makemigrations --check --dry-run`, and `pytest`.

## Capabilities

### New Capabilities
- `openapi-documentation`: Serve OpenAPI 3 schema, Swagger UI, and ReDoc for all v1 API endpoints.
- `ci-quality-pipeline`: Automated linting, migration check, and test execution via GitHub Actions.

### Modified Capabilities
<!-- None -->

## Impact

- `requirements.txt`
- `Hayari/settings/base.py`
- `Hayari/urls.py`
- `.github/workflows/ci.yml`
