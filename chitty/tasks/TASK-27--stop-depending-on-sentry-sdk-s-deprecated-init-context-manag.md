---
title: Stop depending on sentry_sdk's deprecated init context manager
status: planning
labels:
  - sdk
priority: high
created: 2026-10-26
---

## Description

sump.init returns sentry_sdk.init's return value for use as a context manager. sentry_sdk 2.x deprecates that and will remove it in its next major release, and every with sump.init(...) block prints a DeprecationWarning (seen in circuitry with sentry_sdk 2.69.2). Give sump.init its own context manager that initialises the SDK, then flushes and closes the client on exit, so delivery of captured events stays guaranteed without the deprecated API.

## Acceptance Criteria

- [ ] with sump.init(...) works and emits no DeprecationWarning under python -W error::DeprecationWarning
- [ ] Events captured inside the block are stored before the block exits
- [ ] Plain sump.init(...) without with still works for long-running processes

## Notes

Backlog.md ID: TASK-27

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:37Z golden-khaki-heron todo → planning
