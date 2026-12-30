# Proposal: Phase 1 — Security & Known Bug Fixes

## Why

`Users/tests/test_known_issues.py` currently documents six observable security and business-logic defects marked with `@expectedFailure`:
1. Disabled users can still authenticate using stale cached user objects in `CacheJWTAuthentication`.
2. `GoogleOIDC.verify_id_token` accepts untrusted `aud` claims when `azp` is absent.
3. `OTPVerifySerializer` raises `AttributeError` instead of a validation error when no OTP record exists.
4. Withdrawals with insufficient balance can still be saved with `COMPLETE` status.
5. `zarinpal/start/` returns HTTP `200` on invalid payment amounts instead of `400`.
6. Verified Zarinpal donations create duplicate `Donor` records (both in the view and in `donate_fundraising`).

Resolving these defects first ensures authentication, authorization, and financial transactions are safe before hardening infrastructure or adding new tooling.

## What Changes

- Enforce `is_active` checks on cached users in `Users/services/token_cache.py`.
- Fix `aud`/`azp` allow-list validation in `Users/utils/google_auth.py`.
- Guard against missing `OTP` records in `OTPVerifySerializer` (`Users/serializers/users_serializers.py`).
- Validate user balance before allowing `Transaction` withdrawal completion.
- Return HTTP `400` for invalid amounts in `zarinpal/start/` and deduplicate `Donor` creation in `zarinpal/verify/` (`Users/views/transactions_views.py` and `Funds/services/donation.py`).
- Remove `@expectedFailure` decorators in `Users/tests/test_known_issues.py` so all six become strict regression tests.

## Capabilities

### New Capabilities
- `auth-security-fixes`: Harden JWT cache authentication, Google OIDC audience validation, and OTP verification error handling.
- `payment-integrity-fixes`: Enforce withdrawal balance validation, proper HTTP 400 error responses, and single-record donor creation on verified donations.

### Modified Capabilities
<!-- None yet (initial OpenSpec baseline) -->

## Impact

- `Users/services/token_cache.py`
- `Users/utils/google_auth.py`
- `Users/serializers/users_serializers.py`
- `Users/models/transactions_models.py` / `Users/signals/transactions_signals.py`
- `Users/views/transactions_views.py`
- `Funds/services/donation.py`
- `Users/tests/test_known_issues.py`
