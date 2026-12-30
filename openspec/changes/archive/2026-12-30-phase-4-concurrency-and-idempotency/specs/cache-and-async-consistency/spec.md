# Spec Delta: cache-and-async-consistency

## Purpose
Ensure list caches expire cleanly, version increments are race-free, and Celery tasks run only after DB commits.

## ADDED Requirements

### Requirement: Cached lists expire and version bumps are atomic
`cached_list` MUST store entries with a bounded TTL, and `bump_version` MUST initialize missing version keys atomically with `cache.add`.

#### Scenario: Missing version key bumped concurrently
- **WHEN** `bump_version("fundraising:1:donors:ver")` is called on an uninitialized key
- **THEN** the version key is initialized and incremented atomically without losing updates

### Requirement: Notification tasks dispatch after transaction commit
`Notification/signals/notification_signals.py` MUST schedule `send_firebase_task.delay` inside `transaction.on_commit`.

#### Scenario: Notification created inside rolled-back transaction
- **WHEN** a `UserNotification` is created inside an atomic block that rolls back
- **THEN** `send_firebase_task.delay` is never enqueued
