---
title: Serialize concurrent project collectors
status: done
labels:
  - reliability
  - concurrency
  - owner:singletoned
priority: high
depends_on:
  - TASK-12
created: 2026-09-12
---

## Description

Prevent simultaneous coding agents from splitting claim state or corrupting project transitions.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] Concurrent claim subprocesses for one project return the same active claim ID
- [x] Concurrent claim subprocesses return the same ordered occurrence set
- [x] Concurrent acknowledgement retries leave exactly one retained acknowledged claim
- [x] Interrupted acknowledgement can be retried to a successful or already-acknowledged result

## Plan

1. Wrap every claim and acknowledgement state transition in the existing per-project POSIX advisory lock.
2. Keep validation and registry resolution outside the lock, then run recovery, expiry, publication, and acknowledgement atomically while held.
3. Add simultaneous subprocess claim and acknowledgement tests that compare complete JSON results and retained state.
4. Inject failures immediately before and after the acknowledgement rename and prove retry succeeds in both cases.

## Notes

Claim and acknowledgement now acquire the private per-project flock before reading or mutating collector state. Staging recovery, expiry, active-claim redelivery, claim publication, and acknowledgement all execute within the same lock; transport capture remains lock-free.

Subprocess tests queue six claim commands behind a held lock and prove every command returns the same complete JSON claim, ID, timestamp data, and occurrence order with one active directory. Six concurrent acknowledgement retries all return the same success response and leave exactly one retained acknowledged directory. Failure injection before the acknowledgement rename and after the rename but before directory fsync proves a subsequent retry succeeds in both states.

Validation: make check passed 37 tests; Sentry compatibility and package build passed.

Backlog.md ID: TASK-14

## Summary

Serialized collector state transitions with per-project flock and verified identical concurrent claims, idempotent concurrent acknowledgements, and interruption-safe acknowledgement retries.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
