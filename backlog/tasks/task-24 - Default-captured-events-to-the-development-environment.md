---
id: TASK-24
title: Default captured events to the development environment
status: Done
assignee:
  - '@singletoned'
created_date: '2026-09-21 12:13'
updated_date: '2026-09-21 12:18'
labels:
  - bug
  - sdk
dependencies: []
priority: high
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Sump is development-only, but sump.init currently inherits the Sentry SDK's production default when callers omit environment, producing misleading event metadata.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 sump.init supplies environment=development when the caller omits the environment option
- [x] #2 An explicit caller-supplied Sentry environment remains unchanged
- [x] #3 README and generated coding-agent instructions explain the development default and optional explicit override
- [x] #4 Tests verify both default and explicit environments against supported Sentry SDK versions without deprecation warnings
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add a regression test proving omitted environment currently produces incorrect metadata and explicit values remain intact.
2. Default the forwarded Sentry environment option to development without taking ownership away from callers.
3. Update the README and generated coding-agent instructions to state the default and override behavior.
4. Run formatting, full checks, the minimum/current Sentry compatibility matrix, and installed-wheel smoke verification.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added a Sump-owned default of environment=development via setdefault, preserving every explicit caller value. Regression coverage verifies the forwarded default, a staging override, and persisted development metadata in captured envelopes. Expanded the minimum/current Sentry SDK compatibility target to install the local package and run initialization tests alongside transport contracts. README and sump --instructions now explain the default and optional local-label override.

Validation: the new default test failed before implementation with KeyError for the missing environment option; after implementation, 49 tests pass with deprecations treated as errors, 9 initialization/transport tests pass on both sentry-sdk 2.0.0 and 2.69.1, wheel/sdist build succeeds, installed-wheel smoke passes, and git diff --check passes.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Defaulted Sump event metadata to the development environment while preserving explicit caller overrides.
<!-- SECTION:FINAL_SUMMARY:END -->
