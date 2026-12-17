---
title: Expose coding-agent guidance as --instructions
status: done
labels:
  - cli
  - owner:singletoned
priority: high
created: 2026-09-21
---

## Description

The coding-agent guide should be a top-level CLI flag so its invocation is immediately recognizable as command-line help rather than a workflow subcommand.

### References

- TASK-19

## Acceptance Criteria

- [x] sump --instructions prints the coding-agent guide and exits successfully
- [x] The obsolete sump instructions subcommand is rejected
- [x] CLI help, README usage, tests, and installed-wheel smoke coverage use sump --instructions

## Plan

1. Add --instructions as a top-level argparse action and remove the instructions subparser.
2. Update CLI tests first to prove the old interface fails and the new flag works.
3. Update README and installed-wheel smoke usage.
4. Run formatting, checks, compatibility, and installed-wheel smoke verification.

## Notes

Replaced the instructions subcommand with a top-level --instructions flag. A dedicated argparse action writes the Markdown directly to stdout so argparse does not collapse headings, code blocks, or line breaks. The normal required-subcommand behavior remains unchanged for operational commands.

Updated CLI help assertions, README examples and stream documentation, and the installed-wheel smoke invocation. Added regression coverage proving the old sump instructions spelling is rejected as an invalid command.

Validation: the new tests failed against the subcommand interface before implementation; all 40 tests now pass; make smoke built and tested the installed wheel in clean Python 3.10.20; the Sentry SDK compatibility matrix passed; explicit CLI help and old-command rejection checks passed; git diff --check passed.

Backlog.md ID: TASK-20

## Summary

Moved the coding-agent guide from sump instructions to the explicit sump --instructions flag.

## History

- 2026-09-21 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:30Z golden-khaki-heron done → archived
