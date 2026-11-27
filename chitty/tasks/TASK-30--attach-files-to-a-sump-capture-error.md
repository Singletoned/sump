---
title: Attach files to a `sump capture` error
status: review
labels:
  - cli
priority: medium
difficulty: low
created: 2026-11-27
---

## Description

Chitty's `make release` captures failures with `sump capture`, and passes the last 60 log lines in `--context-json` because the bridge cannot store a file. The full log lives in the checkout's `tmp/release/`, which can be cleaned away.

Add a repeatable `--attach PATH` option to `sump capture` (`src/sump/cli.py`). An argparse `type=` reads each file at the boundary and returns `(basename, bytes)`. It raises `ArgumentTypeError` on `OSError`, as `parse_context_json` does, so a bad path fails cleanly before capture. `capture_message` takes the list as a new parameter with no default. Pass them to `capture_message` (`src/sump/_sdk.py`), which adds each one with `scope.add_attachment(bytes=..., filename=<basename>)` inside its isolation scope. Claims already return attachments as Base64 (`_attachment_record` in `src/sump/_claims.py`), and `sump show` (TASK-31) reuses that record.

Out of scope: Python SDK callers, who can already call `scope.add_attachment`, and size limits.

No property test: this passes files through to existing storage with no logic of its own, and the fixed cases are tested directly.

## Acceptance Criteria

- [ ] `sump capture PROJECT --message M --context-json {} --attach a.log --attach b.bin` (with `b.bin` holding non-UTF-8 bytes) stores both files, and `sump claim PROJECT` returns their exact bytes and basenames in `attachments`
- [ ] An `--attach` path that does not exist or cannot be read exits non-zero before anything is captured, leaving no pending occurrence
- [ ] `--instructions` (integration step 4) and `README.md` mention `--attach`

## Plan

Add boundary parsing for repeatable file attachments, pass the bytes and basenames into the SDK isolation scope, cover capture and error paths with CLI tests, and document the option in integration instructions and README.

## Summary

Added repeatable attachment paths to capture, preserving basenames and binary bytes through claims; documented the option and tested missing and unreadable paths. make check passes (62 tests). The new attachment and instruction tests failed before implementation.

## History

- 2026-11-27T10:59:25Z golden-khaki-heron → backlog
- 2026-11-27T10:59:26Z golden-khaki-heron: changed notes
- 2026-11-27T10:59:43Z golden-khaki-heron backlog → planning
- 2026-11-27T11:01:56Z golden-khaki-heron: replaced notes; changed title, labels, priority, difficulty, description, acceptance criteria
- 2026-11-27T11:01:56Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:04:26Z golden-khaki-heron: changed description, acceptance criteria
- 2026-11-27T11:04:26Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:59:15Z jolly-navy-crane todo → doing
- 2026-11-27T11:59:41Z jolly-navy-crane: wrote the plan
- 2026-11-27T12:00:56Z jolly-navy-crane: changed summary
- 2026-11-27T12:01:11Z jolly-navy-crane doing → review
