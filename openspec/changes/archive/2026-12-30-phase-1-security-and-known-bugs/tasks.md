# Tasks: Phase 1 — Security & Known Bug Fixes

## 1. Authentication & Validation Fixes

- [x] 1.1 Update `CacheJWTAuthentication.get_user` in `Users/services/token_cache.py` to reject inactive cached users and ensure cache invalidation when `is_active` changes.
- [x] 1.2 Fix `aud`/`azp` validation logic in `GoogleOIDC.verify_id_token` (`Users/utils/google_auth.py`).
- [x] 1.3 Add `None` guard for `otp_instance` in `OTPVerifySerializer` (`Users/serializers/users_serializers.py`).

## 2. Payment & Donation Integrity Fixes

- [x] 2.1 Prevent `Transaction` `Withdraw` records from being saved as `COMPLETE` when balance is insufficient.
- [x] 2.2 Return HTTP `400` in `zarinpal/start/` (`Users/views/transactions_views.py`) when `amount` is invalid.
- [x] 2.3 Deduplicate `Donor` creation between `zarinpal/verify/` and `Funds/services/donation.py`.

## 3. Regression Verification

- [x] 3.1 Remove `@expectedFailure` decorators in `Users/tests/test_known_issues.py`.
- [x] 3.2 Run `pytest` across all apps and confirm 100% pass rate.
