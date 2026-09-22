---
id: TASK-25
title: Exclude exception local variables by default
status: Done
assignee:
  - '@singletoned'
created_date: '2026-09-22 10:47'
updated_date: '2026-09-22 10:51'
labels:
  - bug
  - sdk
  - performance
dependencies: []
priority: high
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Sentry SDK includes stack-frame local variables by default, so sump claim can emit enormous object graphs that overwhelm coding-agent context and obscure useful error details. Sump should favor compact claim output while retaining an explicit opt-in to full locals.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 sump.init disables Sentry stack-frame local-variable capture when include_local_variables is omitted
- [x] #2 Callers can explicitly set include_local_variables=true when full local context is required
- [x] #3 Claimed exceptions captured with the default do not contain stack-frame vars
- [x] #4 Tests pass against the minimum and current supported Sentry SDK versions
- [x] #5 README and generated coding-agent instructions document the compact default and explicit opt-in
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add a regression test showing that a default captured exception currently includes stack-frame vars, while explicit include_local_variables values remain caller-controlled.
2. Default include_local_variables to false during Sump initialization so large object graphs never enter normal stored envelopes or claim output.
3. Document the compact default and explicit opt-in in the README and generated coding-agent instructions.
4. Run formatting, full checks, minimum/current Sentry compatibility, and installed-wheel smoke verification.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Prioritized claim-size reduction rather than treating this primarily as a data-safety feature. sump.init now defaults include_local_variables to false, preventing stack-frame object graphs from entering stored envelopes and normal claim output; callers retain an explicit include_local_variables=True opt-in. README and sump --instructions describe the compact default. Added an end-to-end envelope assertion that frame vars are absent plus option-forwarding coverage for the opt-in. Also made the isolated minimum-version compatibility command import current src code rather than a cached same-version local package.

Validation: the regression test first failed because captured frames contained vars, including the oversized local registry. After the fix, 50 tests pass with deprecations treated as errors; 10 initialization/transport tests pass on both sentry-sdk 2.0.0 and 2.69.1; wheel/sdist build and installed-wheel smoke pass; git diff --check passes.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Reduced normal claim size by excluding stack-frame local variables by default, with an explicit opt-in for full locals.
<!-- SECTION:FINAL_SUMMARY:END -->
