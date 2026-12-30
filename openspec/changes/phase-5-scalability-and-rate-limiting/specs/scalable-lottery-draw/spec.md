# Spec Delta: scalable-lottery-draw

## Purpose
Ensure monthly lottery draws scale to large user bases without loading all eligible users into memory or running concurrently across workers.

## ADDED Requirements

### Requirement: Lottery draw acquires a distributed lock and samples in bounded memory
`run_active_lottery` MUST acquire a cache-based distributed lock before executing and select winners without mutating an $O(N)$ list in a loop.

#### Scenario: Concurrent lottery task execution
- **WHEN** the distributed lock key is already held by another worker
- **THEN** `run_active_lottery` exits immediately with `{"status": "locked"}` without awarding duplicate prizes
