---
title: Run Sump development checks through Make
status: done
labels:
  - tooling
  - owner:singletoned
priority: medium
depends_on:
  - TASK-3
created: 2026-09-12
---

## Description

Give contributors one documented, repeatable interface for formatting, testing, checking, and building the package.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] mate --list shows setup, format, test, check, and build targets with descriptions
- [x] Each listed target succeeds from a clean checkout after setup
- [x] The format and check targets apply the repository Ruff configuration
- [x] The test target runs the built-in unittest suite

## Plan

1. Add the standard Ruff configuration and a minimal unittest suite.
2. Add mate-compatible setup, format, test, check, and build Make targets.
3. Run every target and verify mate --list from a clean project copy.

## Notes

Added the standard Ruff configuration, a minimal built-in unittest suite, and mate-compatible setup, format, test, check, and build targets.

Validation: mate listed all five targets. In an isolated project copy, setup, format, test (2 tests), check, and build all succeeded.

Backlog.md ID: TASK-4

## Summary

Added and verified the Make-based development workflow, Ruff checks, unittest execution, and package build targets.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:28Z golden-khaki-heron done → archived
