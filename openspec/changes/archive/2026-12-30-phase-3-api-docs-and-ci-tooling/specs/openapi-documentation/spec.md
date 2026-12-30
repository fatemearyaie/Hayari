# Spec Delta: openapi-documentation

## Purpose
Provide machine-readable OpenAPI 3 schema and interactive Swagger/ReDoc documentation for all Hayari APIs.

## ADDED Requirements

### Requirement: OpenAPI schema and Swagger UI endpoints are served
The application MUST expose an OpenAPI 3 schema at `/api/schema/` and interactive documentation at `/api/schema/swagger-ui/` and `/api/schema/redoc/`.

#### Scenario: Developer fetches OpenAPI schema
- **WHEN** a client requests `GET /api/schema/`
- **THEN** the response returns HTTP `200` with a valid OpenAPI 3 schema covering `Users`, `Funds`, `Ads`, `Notification`, and `Lottery` routes
