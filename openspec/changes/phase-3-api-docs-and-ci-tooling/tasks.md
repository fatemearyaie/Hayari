# Tasks: Phase 3 — API Documentation, Dependency Cleanup & CI/CD

## 1. OpenAPI Documentation (`drf-spectacular`)

- [ ] 1.1 Add `drf-spectacular` to `requirements.txt` and `INSTALLED_APPS` in `Hayari/settings/base.py`.
- [ ] 1.2 Set `'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema'` in `REST_FRAMEWORK` settings.
- [ ] 1.3 Register `/api/schema/`, `/api/schema/swagger-ui/`, and `/api/schema/redoc/` in `Hayari/urls.py`.

## 2. Dependency Cleanup

- [ ] 2.1 Remove duplicate `requests` and overlapping `psycopg2-binary`/`django-decouple` entries in `requirements.txt` and pin package versions.

## 3. CI/CD Pipeline

- [ ] 3.1 Add `pyproject.toml` (or `ruff.toml`) with project lint rules.
- [ ] 3.2 Create `.github/workflows/ci.yml` running `ruff check`, `makemigrations --check --dry-run`, and `pytest` with Postgres and Redis service containers.
