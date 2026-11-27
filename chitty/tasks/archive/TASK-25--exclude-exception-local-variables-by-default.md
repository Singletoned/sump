---
title: Exclude exception local variables by default
status: done
labels:
  - bug
  - sdk
  - performance
priority: high
owner: "@singletoned"
created: 2026-09-22
---

## Description

The Sentry SDK includes stack-frame local variables by default, so sump claim can emit enormous object graphs that overwhelm coding-agent context and obscure useful error details. Sump should favor compact claim output while retaining an explicit opt-in to full locals.

## Acceptance Criteria

- [x] sump.init disables Sentry stack-frame local-variable capture when include_local_variables is omitted
- [x] Callers can explicitly set include_local_variables=true when full local context is required
- [x] Claimed exceptions captured with the default do not contain stack-frame vars
- [x] Tests pass against the minimum and current supported Sentry SDK versions
- [x] README and generated coding-agent instructions document the compact default and explicit opt-in

## Plan

1. Add a regression test showing that a default captured exception currently includes stack-frame vars, while explicit include_local_variables values remain caller-controlled.
2. Default include_local_variables to false during Sump initialization so large object graphs never enter normal stored envelopes or claim output.
3. Document the compact default and explicit opt-in in the README and generated coding-agent instructions.
4. Run formatting, full checks, minimum/current Sentry compatibility, and installed-wheel smoke verification.

## Notes

Prioritized claim-size reduction rather than treating this primarily as a data-safety feature. sump.init now defaults include_local_variables to false, preventing stack-frame object graphs from entering stored envelopes and normal claim output; callers retain an explicit include_local_variables=True opt-in. README and sump --instructions describe the compact default. Added an end-to-end envelope assertion that frame vars are absent plus option-forwarding coverage for the opt-in. Also made the isolated minimum-version compatibility command import current src code rather than a cached same-version local package.

Validation: the regression test first failed because captured frames contained vars, including the oversized local registry. After the fix, 50 tests pass with deprecations treated as errors; 10 initialization/transport tests pass on both sentry-sdk 2.0.0 and 2.69.1; wheel/sdist build and installed-wheel smoke pass; git diff --check passes.

Backlog.md ID: TASK-25

## Summary

Reduced normal claim size by excluding stack-frame local variables by default, with an explicit opt-in for full locals.

## History

- 2026-09-22 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:30Z golden-khaki-heron done → archived
