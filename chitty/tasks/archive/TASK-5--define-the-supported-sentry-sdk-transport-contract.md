---
title: Define the supported Sentry SDK transport contract
status: done
labels:
  - sentry
  - compatibility
  - owner:singletoned
priority: high
depends_on:
  - TASK-3
created: 2026-09-12
---

## Description

Establish the tested Sentry SDK 2.x behavior that Sump can safely build on before committing its public capture API.

### References

- IMPLEMENTATION_PLAN.md
- https://docs.sentry.io/platforms/python/migration/1.x-to-2.x
- https://getsentry.github.io/sentry-python/_modules/sentry_sdk/transport.html

## Acceptance Criteria

- [x] Compatibility tests prove that a custom transport receives error envelopes on the minimum and current supported Sentry SDK 2.x versions
- [x] Compatibility tests prove that event envelopes and attachments survive serialization and deserialization
- [x] A test establishes whether custom local transport initialization requires a DSN without permitting network delivery
- [x] A test establishes whether transport write exceptions propagate to the capture caller
- [x] The tested Sentry SDK version range and any failure-contract limitation are documented

## Plan

1. Add an executable transport-contract test covering custom envelope delivery, serialization, attachments, DSN behavior, network isolation, and write exceptions.
2. Run the contract against the selected minimum Sentry SDK 2.x release and the current locked release.
3. Narrow or document the supported range and failure semantics from the observed results.

## Notes

Contract results on sentry-sdk 2.0.0 and locked 2.69.1: a custom transport receives event envelopes without a DSN; event and attachment bytes survive Envelope serialization; and synchronous transport OSError exceptions propagate to the capture caller. Added a compatibility Make target that runs the same three contract tests against both endpoints.

Validation: make compatibility passed 3 tests on each SDK endpoint; make check passed 5 tests.

Backlog.md ID: TASK-5

## Summary

Defined and tested the Sentry SDK 2.x custom transport contract, including no-DSN capture, envelope attachments, no network endpoint, and fail-loud write exceptions.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:28Z golden-khaki-heron done → archived
