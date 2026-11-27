---
id: TASK-27
title: Stop depending on sentry_sdk's deprecated init context manager
status: To Do
assignee: []
created_date: '2026-10-26T21:42:00Z'
labels:
  - sdk
dependencies: []
priority: high
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
sump.init returns sentry_sdk.init's return value for use as a context manager. sentry_sdk 2.x deprecates that and will remove it in its next major release, and every with sump.init(...) block prints a DeprecationWarning (seen in circuitry with sentry_sdk 2.69.2). Give sump.init its own context manager that initialises the SDK, then flushes and closes the client on exit, so delivery of captured events stays guaranteed without the deprecated API.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with sump.init(...) works and emits no DeprecationWarning under python -W error::DeprecationWarning
- [ ] #2 Events captured inside the block are stored before the block exits
- [ ] #3 Plain sump.init(...) without with still works for long-running processes
<!-- AC:END -->
