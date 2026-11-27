---
title: Capture unhandled Django request errors through Sump
status: backlog
priority: low
depends_on:
  - TASK-16
created: 2026-09-12
---

## Description

Prove that a Django application can use Sump with the official Sentry Django integration and expose useful request errors to coding agents. This is intentionally deferred until the core capture and claim workflow is stable.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [ ] An unhandled Django request exception is recorded for the configured Sump project
- [ ] The claimed event includes the exception type, message, stack trace, and request context supplied by the Sentry SDK
- [ ] The integration test completes without sending event data over the network
- [ ] Django setup and supported versions are documented

## Notes

Backlog.md status: Backburner

Backlog.md ID: TASK-1

## History

- 2026-09-12 → backlog
- 2026-11-27T10:42:02Z able-violet-heron: imported task
