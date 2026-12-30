# Spec Delta: payment-integrity-fixes

## Purpose
Ensure financial transactions and donations maintain balance integrity, accurate HTTP status codes, and non-duplicated donor records.

## ADDED Requirements

### Requirement: Withdrawal completion requires sufficient balance
A `Transaction` of type `Withdraw` MUST NOT transition to `COMPLETE` if the user's balance is less than the withdrawal amount.

#### Scenario: Withdrawal exceeds user balance
- **WHEN** a user with `0` balance has a `Withdraw` transaction of `900` saved with `transaction_status=COMPLETE`
- **THEN** the persisted `transaction_status` is not `COMPLETE`

### Requirement: Invalid payment start amount returns HTTP 400
The `zarinpal/start/` endpoint MUST respond with HTTP status `400` when the requested amount is invalid (e.g., `<= 0`).

#### Scenario: Zero or negative amount on payment start
- **WHEN** an authenticated user sends `POST /api/v1/users/zarinpal/start/` with `{"amount": "0"}`
- **THEN** the response HTTP status code is `400`

### Requirement: Verified donation creates a single Donor record
Completing a Zarinpal fundraising donation via `zarinpal/verify/` MUST create exactly one `Donor` record for that transaction.

#### Scenario: Zarinpal verify callback succeeds
- **WHEN** `GET /api/v1/users/zarinpal/verify/` receives a valid callback (`code=100`) for a fundraising transaction
- **THEN** the response status is `200` and exactly one `Donor` record exists for that user and fundraising
