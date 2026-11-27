---
title: Record Sentry error envelopes in the project registry
status: done
labels:
  - core
  - storage
priority: high
owner: "@singletoned"
depends_on:
  - TASK-6
created: 2026-09-12
---

## Description

Persist each captured error or message as a complete local occurrence without exposing partial records to collectors.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] Captured exceptions and messages create separate pending occurrences under the configured project
- [x] Envelopes without an event item do not create pending occurrences
- [x] Each pending occurrence preserves the complete serialized envelope and associated attachments
- [x] A collector cannot observe a pending occurrence before its complete contents are durably installed
- [x] Registry directories and event files deny group and world access
- [x] Permission, malformed-path, and disk write failures surface as explicit errors

## Plan

1. Resolve and create a private per-user registry layout only when an event is captured.
2. Persist event envelopes through same-filesystem temporary files, fsync, and atomic rename into project pending storage.
3. Filter non-event envelopes and keep transport flush/kill synchronous no-ops.
4. Add real SDK capture, attachment, permissions, partial-write, malformed-path, permission, and disk-failure tests.

## Notes

Added platformdirs-based state resolution with an absolute SUMP_STATE_DIR override, private root/project/pending/tmp directories, and 0600 envelope files. LocalTransport now filters non-event envelopes and synchronously stores event envelopes through a same-filesystem temporary file, file fsync, atomic replace, and pending-directory fsync.

Partial serialization and file-sync failures leave no visible pending occurrence. Exact serialized envelopes retain attachments. Explicit tests cover exceptions, messages, ignored envelopes, permissions, malformed roots, relative/empty overrides, permission failures, and disk-sync failures.

Validation: make check passed 20 tests; the Sentry compatibility matrix remained green on 2.0.0 and 2.69.1.

Backlog.md ID: TASK-7

## Summary

Implemented durable private event-envelope capture with event filtering, atomic pending visibility, attachment preservation, and fail-loud storage errors.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:28Z golden-khaki-heron done → archived
