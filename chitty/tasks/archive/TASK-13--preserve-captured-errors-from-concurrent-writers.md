---
title: Preserve captured errors from concurrent writers
status: done
labels:
  - reliability
  - concurrency
priority: high
owner: "@singletoned"
depends_on:
  - TASK-7
created: 2026-09-12
---

## Description

Keep successful application captures complete and collectible when multiple local processes write to one project.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] Concurrent subprocess writers produce one uniquely identified occurrence per successful capture
- [x] Every occurrence produced by concurrent writers deserializes as a complete Sentry envelope
- [x] A collector holding the project claim lock does not block a transport write
- [x] No successfully captured occurrence is omitted from successive acknowledged claim batches

## Plan

1. Add a private per-project POSIX claim-lock primitive while keeping transport capture completely lock-free.
2. Launch multiple subprocess writers against one project and verify unique files and complete deserializable envelopes.
3. Hold the project lock while a subprocess captures to prove collector coordination cannot block transport writes.
4. Drain all concurrent captures through successive 100-item claims and acknowledgements and verify no successful capture is omitted.

## Notes

Added a per-project POSIX advisory claim-lock primitive backed by a private project.lock file. Transport storage remains lock-free and does not inspect or acquire this lock.

Subprocess tests launch six writers concurrently, each synchronously capturing 20 events into one project. All 120 successful captures produce unique filenames, deserialize as complete Sentry envelopes, and preserve the exact message set. Successive claim/acknowledge batches contain 100 and 20 events with no duplicates or omissions. A separate subprocess capture completes while the parent process holds the project claim lock.

Validation: make check passed 35 tests; Sentry compatibility and package build passed.

Backlog.md ID: TASK-13

## Summary

Verified lock-free concurrent transport writes with unique durable envelopes, non-blocking capture under the collector lock, and omission-free multi-batch collection.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
