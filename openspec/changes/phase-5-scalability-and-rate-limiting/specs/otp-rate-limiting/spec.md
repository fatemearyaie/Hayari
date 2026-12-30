# Spec Delta: otp-rate-limiting

## Purpose
Protect OTP generation and verification endpoints from SMS/email bombing and brute-force attacks.

## ADDED Requirements

### Requirement: OTP endpoints enforce dedicated throttle scopes
`OTPGeneratorView` and `OTPVerifyView` MUST configure dedicated DRF throttle scopes (`otp_request` and `otp_verify`).

#### Scenario: Throttle rates configured in settings
- **WHEN** `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]` is inspected
- **THEN** `otp_request` and `otp_verify` rates are defined and strictly lower than the general `custom` scope
