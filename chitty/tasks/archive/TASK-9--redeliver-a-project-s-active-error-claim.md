---
title: Redeliver a project's active error claim
status: done
labels:
  - core
  - reliability
priority: high
owner: "@singletoned"
depends_on:
  - TASK-8
created: 2026-09-12
---

## Description

Provide at-least-once retrieval when a coding agent retries after interruption without requiring it to remember extra recovery state.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] A project can have no more than one active claim
- [x] Repeating sump claim PROJECT before acknowledgement returns the same claim ID
- [x] A redelivered active claim contains the same ordered occurrences and immutable claim timestamps
- [x] Events captured after claim creation remain pending for a later claim

## Plan

1. Detect and validate the single persisted active claim before considering pending occurrences.
2. Rebuild redelivery JSON from immutable claim metadata and its recorded envelope order.
3. Fail plainly on multiple active claims or inconsistent active-claim contents.
4. Test stable repeat delivery and ensure newly captured events remain pending.

## Notes

Claim now checks for an existing active claim before inspecting pending occurrences, validates that exactly one claim directory and its immutable metadata agree, and reconstructs output in the originally recorded occurrence order. Multiple active claims and inconsistent claim state fail plainly rather than selecting one. Events captured after claim creation remain untouched in pending while retries return byte-equivalent JSON data.

Validation: make check passed 26 tests; Sentry compatibility passed on 2.0.0 and 2.69.1.

Backlog.md ID: TASK-9

## Summary

Added stable active-claim redelivery with immutable metadata/order, pending-event isolation, and explicit multiple-claim corruption detection.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
