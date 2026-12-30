# Proposal: Phase 5 — Scalability, Lottery Sampling & Rate Limiting

## Why

- `Lottery/tasks.py` (`run_active_lottery`) loads all eligible users into memory, uses $O(N \cdot K)$ list `pop()`, and lacks a distributed lock across workers.
- `OTPGeneratorView` and `OTPVerifyView` share the broad `500/minute` throttle or have no endpoint-specific rate limit, leaving OTP SMS/email endpoints exposed to abuse.
- `TransactionView` produces `UnorderedObjectListWarning` and uses offset pagination on growing tables.

## What Changes

- Add distributed lock (`cache.add` lease) and streaming weighted reservoir sampling (`O(K)` memory) to `run_active_lottery`.
- Add dedicated `otp_request` and `otp_verify` throttle scopes in `Hayari/settings/base.py` and `Users/views/users_views.py`.
- Add explicit ordering and `CursorPagination` support for high-volume transaction/notification feeds.

## Capabilities

### New Capabilities
- `scalable-lottery-draw`: Distributed lock and bounded-memory weighted sampling in `run_active_lottery`.
- `otp-rate-limiting`: Endpoint-specific throttling for OTP generation and verification.

### Modified Capabilities
<!-- None -->

## Impact

- `Lottery/tasks.py`
- `Hayari/settings/base.py`
- `Users/views/users_views.py`
- `Users/views/transactions_views.py`
