---
title: Initialize Sentry SDK for a local Sump project
status: done
labels:
  - core
  - sentry
priority: high
owner: "@singletoned"
depends_on:
  - TASK-5
created: 2026-09-12
---

## Description

Let applications opt into local capture with a small Sentry-like initialization call while preventing accidental remote delivery.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] sump.init accepts a valid explicit project slug and initializes the Sentry SDK with Sump's transport
- [x] Sentry options other than dsn and transport are forwarded unchanged
- [x] Caller-supplied dsn or transport options raise a clear configuration error
- [x] Missing or invalid project identifiers raise a clear validation error without creating registry files
- [x] Initialization does not send data over the network

## Plan

1. Add strict project-slug validation and a configured local transport type.
2. Implement sump.init as a typed wrapper that rejects dsn/transport conflicts and forwards all other options.
3. Test real SDK initialization, option forwarding, validation failures, and network isolation.

## Notes

Added sump.init with lowercase project-slug validation and explicit rejection of caller-managed dsn/transport options. Other SDK options are forwarded to a configured LocalTransport. Invalid configuration is rejected before registry access.

The actual SDK initialization test runs with socket connection creation disabled and confirms the active client uses LocalTransport with no parsed DSN. Until TASK-7 adds storage, capture_envelope fails loudly instead of dropping an event.

Validation: make check passed 10 tests; make compatibility still passed on sentry-sdk 2.0.0 and 2.69.1.

Backlog.md ID: TASK-6

## Summary

Added the local-only sump.init API with project validation, safe Sentry option forwarding, conflict rejection, and no-network initialization tests.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:28Z golden-khaki-heron done → archived
