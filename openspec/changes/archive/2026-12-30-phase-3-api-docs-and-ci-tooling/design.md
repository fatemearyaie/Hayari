# Design: Phase 3 — API Documentation, Dependency Cleanup & CI/CD

## Context

`Hayari` uses DRF with a custom `CustomRenderer` (`utils/response_renderer.py`) and `CacheJWTAuthentication`. `drf-spectacular` works cleanly with DRF when `DEFAULT_SCHEMA_CLASS` is configured.

## Goals / Non-Goals

**Goals:**
- Provide accurate, zero-maintenance API docs for frontend/mobile teams.
- Prevent regressions and dependency drift via pinned requirements and GitHub Actions.

**Non-Goals:**
- Rewriting existing serializers or changing API response formats.

## Decisions

1. **OpenAPI Library**: Use `drf-spectacular` over `drf-yasg` because it supports Django 5.2 and OpenAPI 3.0/3.1 natively.
2. **Linter**: Use `ruff` for fast Python linting/formatting in CI without heavy runtime overhead.
3. **Requirements Cleanup**: Remove duplicate `requests`, choose `psycopg[binary]` (or `psycopg2-binary` consistently), and keep `python-decouple`.

## Risks / Trade-offs

- Some custom `APIView` endpoints without `serializer_class` may emit `drf-spectacular` warnings until `@extend_schema` annotations are added incrementally.
