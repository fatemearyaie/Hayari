# Proposal: Phase 4 — Concurrency, Idempotency & Async Decoupling

## Why

Under concurrent traffic or network retries, several write paths are vulnerable to duplicate side effects or race conditions:
- `PaymentViewSet.start` creates duplicate `PENDING` transactions or double-charges wallet balances if retried.
- `Funds/services/list_cache.py` writes cache keys without TTL and uses non-atomic `get + set` on `bump_version` cache misses.
- `Notification/signals/notification_signals.py` dispatches `send_firebase_task.delay(...)` before the enclosing DB transaction commits, and `donate_fundraising` calls `send_notification` synchronously inside the locked `FundRaising` transaction.

## What Changes

- Support `Idempotency-Key` header in `PaymentViewSet.start` backed by Redis/cache.
- Make `bump_version` atomic with `cache.add` and enforce a default TTL on `cached_list`.
- Defer `send_firebase_task.delay(...)` and donation notifications via `transaction.on_commit`.

## Capabilities

### New Capabilities
- `payment-idempotency`: Prevent duplicate payment initialization on client retries via `Idempotency-Key`.
- `cache-and-async-consistency`: Atomic version bumping with bounded cache TTL and `on_commit` notification dispatch.

### Modified Capabilities
<!-- None -->

## Impact

- `Users/views/transactions_views.py`
- `Funds/services/list_cache.py`
- `Funds/services/donation.py`
- `Notification/signals/notification_signals.py`
