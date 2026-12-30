# Design: Phase 4 — Concurrency, Idempotency & Async Decoupling

## Context

`Hayari` uses Redis (`django_redis`) in production and `LocMemCache` in unit tests, and Celery for async tasks.

## Goals / Non-Goals

**Goals:**
- Prevent duplicate payments on retries.
- Bound Redis memory usage for list caches and eliminate `on_commit` race conditions.

**Non-Goals:**
- Introducing an external distributed idempotency store (PostgreSQL table); Redis cache with short TTL (e.g., 10 minutes) suffices for payment start retries.

## Decisions

1. **Idempotency-Key Cache**: Keyed by `idempotency:payment:{user.pk}:{key}` with `timeout=600`. Returns stored `{status, data}` if present.
2. **Atomic `bump_version`**: Call `cache.add(version_key, 1)` then `cache.incr(version_key)`, keeping fallback for backends where `incr` behaves differently.
3. **Safe `on_commit`**: Wrap `send_firebase_task.delay(data)` in `transaction.on_commit(lambda: send_firebase_task.delay(data))`.

## Risks / Trade-offs

- If Redis is flushed, idempotency keys expire early; acceptable for short-lived `zarinpal/start/` retries since `verify/` already enforces DB-level `select_for_update` idempotency.
