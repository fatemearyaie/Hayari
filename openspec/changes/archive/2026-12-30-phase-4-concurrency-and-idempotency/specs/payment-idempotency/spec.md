# Spec Delta: payment-idempotency

## Purpose
Ensure repeated payment start requests with the same Idempotency-Key return the cached response without creating duplicate transactions.

## ADDED Requirements

### Requirement: Payment start honors Idempotency-Key header
When an authenticated user sends `POST /api/v1/users/zarinpal/start/` with an `Idempotency-Key` header, repeated identical requests MUST return the original response without creating additional `Transaction` or `Donor` records.

#### Scenario: Duplicate payment start with same Idempotency-Key
- **WHEN** a user sends two `POST /api/v1/users/zarinpal/start/` requests with `Idempotency-Key: key-123`
- **THEN** only one `Transaction` is created and the second request returns the cached response payload
