# Spec Delta: ci-quality-pipeline

## Purpose
Ensure every push and pull request is automatically checked for style, migration consistency, and test regressions.

## ADDED Requirements

### Requirement: CI pipeline validates lint, migrations, and tests
A GitHub Actions workflow MUST run `ruff check`, `python manage.py makemigrations --check --dry-run`, and `pytest` on every push and pull request to `master`.

#### Scenario: Pull request opened against master
- **WHEN** a pull request is opened or updated on `master`
- **THEN** the CI workflow executes linting, migration drift checks, and the full `pytest` suite
