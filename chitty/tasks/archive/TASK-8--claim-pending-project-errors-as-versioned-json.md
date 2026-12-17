---
title: Claim pending project errors as versioned JSON
status: done
labels:
  - core
  - cli
  - owner:singletoned
priority: high
depends_on:
  - TASK-7
created: 2026-09-12
---

## Description

Allow a coding agent to claim a bounded, project-specific batch of captured errors through a stable machine-readable command.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] sump claim PROJECT returns one JSON document with schema_version 1 and claim metadata
- [x] A non-empty claim contains at most the 100 oldest pending occurrences for only the requested project
- [x] Each occurrence includes its identity, capture time, envelope headers, raw Sentry event, and Base64 attachment records
- [x] Attachment records retain filename and content type metadata
- [x] A project with no eligible occurrences returns claim_id null and an empty occurrences array
- [x] Malformed stored envelopes cause a non-zero command failure with a traceback on stderr

## Plan

1. Add persisted claim directories and deterministic occurrence filename parsing.
2. Parse up to 100 oldest pending envelopes into the versioned claim schema, including raw events and Base64 attachments.
3. Add the claim CLI subcommand while allowing errors to propagate to stderr with a non-zero exit.
4. Test project isolation, ordering/bounds, empty output, attachment metadata, and malformed-envelope failures.

## Notes

Implemented sump claim PROJECT with schema version 1, persisted claim metadata, a fixed 100-occurrence limit, chronological selection, project isolation, raw event/envelope data, and Base64 attachment records. Empty projects return a null claim ID without creating state. Malformed envelopes propagate through the CLI as non-zero failures with full tracebacks.

Validation: make check passed 24 tests; Sentry compatibility passed on 2.0.0 and 2.69.1; package build and the sump entry-point empty-claim smoke test passed.

Backlog.md ID: TASK-8

## Summary

Added the versioned JSON claim command with bounded oldest-first project claims, complete event and attachment data, empty results, and fail-loud corruption handling.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
