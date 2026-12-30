# Spec Delta: auth-security-fixes

## Purpose
Ensure authentication paths reject inactive users, untrusted Google OIDC audiences, and missing OTP records with proper errors.

## ADDED Requirements

### Requirement: Cached JWT authentication must reject inactive users
`CacheJWTAuthentication.get_user` MUST verify that the returned user is active even when served from Redis cache.

#### Scenario: Disabled user with cached object
- **WHEN** a user object is cached in Redis and the user's `is_active` flag is set to `False` in the database
- **THEN** `CacheJWTAuthentication.get_user` raises `AuthenticationFailed` instead of authenticating the disabled user

### Requirement: Google OIDC verification must enforce audience allow-list
`GoogleOIDC.verify_id_token` MUST reject any token whose `aud` claim is not in `GOOGLE_ALLOWED_CLIENT_IDS` unless a valid `azp` is present and allowed.

#### Scenario: Untrusted audience without azp
- **WHEN** a Google ID token has an `aud` not in `GOOGLE_ALLOWED_CLIENT_IDS` and no `azp` claim
- **THEN** `GoogleOIDC.verify_id_token` raises `ValueError("Audience not allowed")`

### Requirement: OTP verification must handle missing OTP records gracefully
`OTPVerifySerializer` MUST return a DRF `ValidationError` when no matching OTP exists for the provided username.

#### Scenario: Unknown username or missing OTP
- **WHEN** `OTPVerifySerializer` validates `{"username": "09120000000", "otp": "123456"}` and no OTP record exists
- **THEN** `serializer.is_valid()` returns `False` with an error key in `serializer.errors` and does not raise `AttributeError`
