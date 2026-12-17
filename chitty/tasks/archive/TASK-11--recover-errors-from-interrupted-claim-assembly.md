---
title: Recover errors from interrupted claim assembly
status: done
labels:
  - reliability
  - storage
  - owner:singletoned
priority: high
depends_on:
  - TASK-9
created: 2026-09-12
---

## Description

Ensure a collector crash during multi-file claim construction cannot strand or omit captured occurrences.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] A claim becomes visible only after all selected envelopes and immutable claim metadata are complete
- [x] The next project operation returns every envelope from an incomplete staged claim to eligibility
- [x] Failure injection after moving any number of selected envelopes demonstrates that none are omitted
- [x] Multiple active claims or inconsistent claim metadata produce an explicit registry-corruption error

## Plan

1. Assemble claims in a private staging directory and expose them only through one final atomic directory rename.
2. Recover every staged envelope back to pending at the start of claim and acknowledgement operations.
3. Introduce an explicit RegistryCorruptionError for multiple active claims, malformed metadata, and inconsistent directory contents.
4. Inject failures after each envelope transition and before publication to prove complete next-operation recovery.

## Notes

Claims are now assembled under a private staging/<claim-id> directory. Metadata is fsynced, selected envelopes are moved and the staged directory is fsynced, then one atomic directory rename publishes the complete active claim. Claim and acknowledgement operations first recover all valid staged envelopes to pending and remove incomplete staging state.

Added RegistryCorruptionError and explicit validation for multiple active claims, missing/malformed/mismatched metadata, inconsistent envelope lists, invalid staging entries, and filename collisions. Failure injection interrupts after zero, one, two, or all three envelope moves (including before final publication); every case exposes no active claim and the next operation returns all occurrences in order.

Validation: make check passed 31 tests; Sentry compatibility and package build passed.

Backlog.md ID: TASK-11

## Summary

Added atomic staged claim publication, deterministic interrupted-claim recovery, exhaustive move-boundary failure tests, and explicit registry-corruption diagnostics.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
