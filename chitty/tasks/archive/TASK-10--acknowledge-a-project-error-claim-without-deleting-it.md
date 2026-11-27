---
title: Acknowledge a project error claim without deleting it
status: done
labels:
  - core
  - cli
priority: high
owner: "@singletoned"
depends_on:
  - TASK-9
created: 2026-09-12
---

## Description

Let coding agents mark a represented batch complete while preserving its source records for later inspection.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] sump acknowledge PROJECT CLAIM_ID returns versioned JSON confirming acknowledgement
- [x] Acknowledged occurrences do not appear in later normal claims
- [x] Acknowledged claim metadata and envelopes remain in local registry storage
- [x] Repeating acknowledgement for the same project and claim ID returns success
- [x] An unknown project or claim ID produces a non-zero command failure

## Plan

1. Add an acknowledged registry area and validate claim IDs and persisted claim state.
2. Acknowledge by atomically moving the active claim directory into retained acknowledged storage and fsyncing both directories.
3. Return the same versioned success response for first and repeated acknowledgement.
4. Add CLI coverage for retention, exclusion from later claims, idempotency, and unknown project/claim failures.

## Notes

Added sump acknowledge PROJECT CLAIM_ID and a versioned acknowledgement response. Acknowledgement validates project/claim identity, atomically moves the complete active claim directory into private acknowledged storage, and fsyncs both source and destination directories. Existing acknowledged claims are validated and return the same success response; unknown projects and claims fail with full CLI tracebacks.

Tests prove acknowledged envelope bytes and claim metadata remain unchanged, acknowledged occurrences are excluded from subsequent claims, retry is idempotent, and later pending events remain collectible. Validation: make check passed 29 tests; Sentry compatibility and package build passed.

Backlog.md ID: TASK-10

## Summary

Implemented atomic, retained, idempotent claim acknowledgement with versioned CLI output and explicit unknown-claim failures.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
