# Design: Phase 5 — Scalability, Lottery Sampling & Rate Limiting

## Context

`run_active_lottery` runs every minute via Celery Beat. `OTPGeneratorView` and `OTPVerifyView` are public `APIView` endpoints.

## Goals / Non-Goals

**Goals:**
- Prevent duplicate lottery executions and reduce memory footprint via A-Res weighted reservoir sampling (`key = random.random() ** (1.0 / weight)` with a min-heap of size `K` over `.iterator(chunk_size=1000)`).
- Enforce strict OTP rate limits.
- Eliminate `UnorderedObjectListWarning` on `TransactionView`.

**Non-Goals:**
- Changing pagination response shapes for existing endpoints that might break mobile clients.

## Decisions

1. **A-Res Weighted Reservoir Sampling**: Uses `heapq` of size `winners_count` over `.values_list("id", "month_score").iterator(chunk_size=1000)`. Mathematically equivalent to weighted sampling without replacement, using $O(K)$ memory instead of $O(N)$.
2. **Cache Lock**: `cache.add("lock:run_active_lottery", "1", timeout=55)` with `try/finally: cache.delete(...)`, which works on both Redis and `LocMemCache`.

## Risks / Trade-offs

- If `otp_request` is set to `5/minute`, automated tests that hit OTP generation more than 5 times in a single test class may hit `429` unless `LocMemCache` is cleared or throttles are scoped cleanly; we will check existing tests to ensure compatibility.
