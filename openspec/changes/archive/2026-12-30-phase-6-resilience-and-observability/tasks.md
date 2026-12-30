# Tasks: Phase 6 — Resilience & Observability

## 1. Gateway Resilience

- [x] 1.1 Add `timeout=10` and `requests.RequestException` handling in `Users/views/transactions_views.py` (`status_check` and `PaymentViewSet.request`).

## 2. Observability & Celery DLQ

- [x] 2.1 Create `Hayari/middleware.py` with `RequestIDMiddleware` and `RequestIDFilter`, and wire into `Hayari/settings/base.py`.
- [x] 2.2 Add Celery `task_failure` signal handler in `Hayari/celery.py`.

## 3. Verification

- [x] 3.1 Add unit tests for Zarinpal timeouts/errors, `X-Request-ID` propagation, and `task_failure` logging.
