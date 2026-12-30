# Spec Delta: container-health-and-migrations

## Purpose
Provide a service health endpoint and deterministic container startup without runtime `makemigrations`.

## ADDED Requirements

### Requirement: Health check endpoint reports database and Redis status
`GET /health/` MUST verify PostgreSQL and Redis connectivity and return HTTP `200` when healthy or `503` when a dependency is unreachable.

#### Scenario: All dependencies are reachable
- **WHEN** a client requests `GET /health/` and both PostgreSQL and Redis respond
- **THEN** the endpoint returns HTTP `200` with status details for `database` and `redis`

#### Scenario: Dependency is unreachable
- **WHEN** a client requests `GET /health/` and either PostgreSQL or Redis fails
- **THEN** the endpoint returns HTTP `503`

### Requirement: Container startup must not generate migrations at runtime
`entrypoint.sh` MUST only apply existing migrations (`migrate --noinput`) and MUST NOT run `makemigrations`.

#### Scenario: Production container boots with RUN_MIGRATIONS=1
- **WHEN** `entrypoint.sh` executes with `RUN_MIGRATIONS=1`
- **THEN** only `python manage.py migrate --noinput` runs without creating new migration files
