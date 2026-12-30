# Design: Phase 6 — Resilience & Observability

## Context

`Hayari` runs behind Gunicorn (`--timeout 15`) with Uvicorn workers and Celery workers.

## Goals / Non-Goals

**Goals:**
- Keep external gateway timeouts (`10s`) below Gunicorn worker timeout (`15s`).
- Attach `X-Request-ID` to every request/response and log line without breaking existing log formatters.

**Non-Goals:**
- Deploying external OpenTelemetry collectors or Prometheus exporters.

## Decisions

1. **Thread-safe `contextvars` for Request ID**: Use Python `contextvars.ContextVar` in `Hayari/middleware.py` with a `logging.Filter` so `[{request_id}]` is available to all loggers.
2. **Celery `task_failure` signal**: Log task name, `task_id`, args, kwargs, and exception at `ERROR` level in `Hayari/celery.py`.

## Risks / Trade-offs

- None; `RequestIDFilter` defaults to `"-"` outside HTTP requests (e.g., Celery tasks or management commands).
