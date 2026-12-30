# Spec Delta: gateway-resilience

## Purpose
Prevent Gunicorn worker starvation and unhandled 500 errors when the Zarinpal payment gateway times out or is unreachable.

## ADDED Requirements

### Requirement: Zarinpal HTTP calls enforce timeouts and handle network errors
Calls to `ZP_API_REQUEST` and `ZP_API_VERIFY` MUST pass `timeout=10` and catch `requests.RequestException`.

#### Scenario: Zarinpal request endpoint times out
- **WHEN** `requests.post` raises `requests.Timeout` during `zarinpal/request/`
- **THEN** the view returns HTTP `503` instead of an unhandled 500 exception
