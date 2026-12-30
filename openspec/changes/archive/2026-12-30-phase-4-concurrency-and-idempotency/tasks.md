# Tasks: Phase 4 — Concurrency, Idempotency & Async Decoupling

## 1. Payment Idempotency

- [x] 1.1 Add `Idempotency-Key` header handling in `PaymentViewSet.start` (`Users/views/transactions_views.py`).

## 2. Cache & Async Consistency

- [x] 2.1 Add bounded TTL to `cached_list` and atomic `cache.add` initialization to `bump_version` in `Funds/services/list_cache.py`.
- [x] 2.2 Wrap `send_firebase_task.delay` in `transaction.on_commit` in `Notification/signals/notification_signals.py` and defer `send_notification` via `transaction.on_commit` in `Funds/services/donation.py`.

## 3. Verification

- [x] 3.1 Add unit tests for `Idempotency-Key`, cache TTL/bump, and `on_commit` rollback safety.
