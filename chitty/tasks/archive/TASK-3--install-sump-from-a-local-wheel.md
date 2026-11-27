---
title: Install Sump from a local wheel
status: done
labels:
  - tooling
  - packaging
priority: high
owner: "@singletoned"
created: 2026-09-12
---

## Description

Provide the minimum package structure and metadata needed to install Sump locally on its supported Python versions.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] uv resolves and installs the project from a clean checkout on Python 3.10 or newer
- [x] uv build produces both a wheel and source distribution
- [x] Installing the built wheel makes the sump package importable
- [x] Installing the built wheel provides a sump command whose --help invocation succeeds

## Plan

1. Add the src-layout Hatchling package metadata and placeholder sump module/CLI.
2. Resolve runtime and development dependencies with uv.
3. Build wheel and source distribution.
4. Install the wheel into an isolated environment and verify import plus sump --help.

## Notes

Initialized the package with uv using a src layout and Hatchling. Added sentry-sdk 2.x, platformdirs, Ruff, a typed argparse entry point, and standard build/cache ignores.

Validation: uv locked sync succeeded in an isolated Python 3.10.20 project copy; uv build produced dist/sump-0.1.0-py3-none-any.whl and dist/sump-0.1.0.tar.gz; installing the wheel into a temporary environment passed import and sump --help checks.

Backlog.md ID: TASK-3

## Summary

Created the installable Sump package skeleton and verified clean Python 3.10 sync, wheel/sdist builds, installed import, and CLI help.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:28Z golden-khaki-heron done → archived
