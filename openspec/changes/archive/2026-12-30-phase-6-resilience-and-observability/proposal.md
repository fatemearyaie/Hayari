# Proposal: Phase 6 — Resilience & Observability

## Why

- External HTTP calls to Zarinpal (`Users/views/transactions_views.py`) have no `timeout` and no `RequestException` handling, risking Gunicorn worker exhaustion on gateway slowdowns.
- Requests lack a correlation ID (`X-Request-ID`) across logs and HTTP responses.
- Failed Celery tasks have no centralized `task_failure` logging hook for dead-letter visibility.

## What Changes

- Add explicit `timeout=10` and `requests.RequestException` handling (returning HTTP `503` / `error_payment.html`) to Zarinpal calls.
- Add `RequestIDMiddleware` (`Hayari/middleware.py`) injecting `X-Request-ID` into responses and log records.
- Add Celery `task_failure` signal handler in `Hayari/celery.py` for structured dead-letter/failure logging.

## Capabilities

### New Capabilities
- `gateway-resilience`: Timeout and network error handling on Zarinpal HTTP calls.
- `request-tracing-and-dlq`: Correlation `X-Request-ID` middleware and Celery `task_failure` hook.

### Modified Capabilities
<!-- None -->

## Impact

- `Users/views/transactions_views.py`
- `Hayari/middleware.py`
- `Hayari/settings/base.py`
- `Hayari/celery.py`
