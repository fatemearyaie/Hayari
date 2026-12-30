# Tasks: Phase 5 — Scalability, Lottery Sampling & Rate Limiting

## 1. Scalable Lottery Draw

- [x] 1.1 Add distributed cache lock and A-Res weighted reservoir sampling (`heapq` + `.iterator()`) in `Lottery/tasks.py`.

## 2. Rate Limiting & Query Ordering

- [x] 2.1 Add `otp_request` and `otp_verify` throttle rates in `Hayari/settings/base.py` and apply `throttle_scope` on `OTPGeneratorView` and `OTPVerifyView`.
- [x] 2.2 Add deterministic `.order_by("-created_at", "-id")` on `TransactionView.get_queryset()` (`Users/views/transactions_views.py`).

## 3. Verification

- [x] 3.1 Add unit tests for lottery lock contention, weighted reservoir sampling, and OTP throttle scopes.
