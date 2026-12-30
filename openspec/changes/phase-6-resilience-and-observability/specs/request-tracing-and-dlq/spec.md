# Spec Delta: request-tracing-and-dlq

## Purpose
Provide end-to-end request correlation IDs and centralized Celery failure logging.

## ADDED Requirements

### Requirement: Every HTTP response includes an X-Request-ID header
`RequestIDMiddleware` MUST propagate an incoming `X-Request-ID` header or generate a UUID, attach it to the response header, and expose it to the logging filter.

#### Scenario: Client sends request without X-Request-ID
- **WHEN** a client requests any endpoint without `X-Request-ID`
- **THEN** the HTTP response includes a non-empty `X-Request-ID` header
