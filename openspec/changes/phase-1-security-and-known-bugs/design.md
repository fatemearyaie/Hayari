# Design: Phase 1 — Security & Known Bug Fixes

## Context

All six issues are already captured as executable `@expectedFailure` tests in `Users/tests/test_known_issues.py`. Each fix is localized to its module and can be verified immediately with `pytest`.

## Goals / Non-Goals

**Goals:**
- Fix all 6 defects and convert the `@expectedFailure` tests into passing regression tests.
- Keep existing API response envelopes (`utils.response_renderer.CustomRenderer`) intact.

**Non-Goals:**
- Refactoring unrelated payment gateways or introducing new authentication providers.

## Decisions

1. **JWT Cache Active Check**: In `CacheJWTAuthentication.get_user`, check `if not user.is_active: raise AuthenticationFailed(...)` on cached hits, and additionally invalidate `user:obj:<id>` when `is_active` changes (or query `is_active` cheaply).
2. **Google OIDC Audience Check**: Change condition in `GoogleOIDC.verify_id_token` so `aud not in allowed` is rejected when `azp` is missing or also not in `allowed`: `if aud not in allowed and (not azp or azp not in allowed):`.
3. **OTP Guard**: Check `if not otp_instance:` before accessing `otp_instance.otp` in `OTPVerifySerializer`.
4. **Donation Deduplication**: Remove redundant `Donor.objects.create(...)` from either the Zarinpal verify view or `donate_fundraising` so `Donor` creation lives in a single atomic service path.

## Risks / Trade-offs

- **Cache staleness**: Checking `user.is_active` on a cached object only catches deactivations after cache expiry unless cache invalidation on `CustomUser.save()` / `update()` is also ensured; both should be paired.
