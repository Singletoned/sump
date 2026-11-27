---
title: Attach files to a `sump capture` error
status: done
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

- [x] `sump capture PROJECT --message M --context-json {} --attach a.log --attach b.bin` (with `b.bin` holding non-UTF-8 bytes) stores both files, and `sump claim PROJECT` returns their exact bytes and basenames in `attachments`
- [x] An `--attach` path that does not exist or cannot be read exits non-zero before anything is captured, leaving no pending occurrence
- [x] `--instructions` (integration step 4) and `README.md` mention `--attach`

## Plan

Strengthen the bad-path test to assert the file-reading error for each invalid path, verify it fails against the pre-feature code and passes with the implementation, then run the project checks.

## Notes

Review failed (tests): The bad-path test also passes without attachment support, so it does not establish the required boundary behavior.
1: pass - `make check` passes; applying the branch tests at the merge base and running `uv run python -m unittest discover -s tests -p test_cli.py` fails `test_capture_attaches_files_and_claim_returns_exact_bytes` with unrecognized `--attach`.
2: fail - The same merge-base test run passes `test_capture_rejects_unreadable_attachment_before_capture`: argparse rejects the unknown option and includes the path in its error, satisfying the current assertions. Assert a file-reading error rather than merely the path, and verify the test fails at the merge base while still checking no occurrence is captured.
3: pass - `README.md` and integration step 4 mention `--attach`; the merge-base test run fails `test_instructions_need_no_project_and_cover_the_agent_workflow` because the instructions lack it.

The strengthened bad-path test fails at the merge base because argparse reports an unrecognized option rather than a file-reading error; it passes with attachment support. Both missing files and directory paths are checked, with no pending occurrence.

Reviewed: The earlier bad-path test finding is resolved.
1: pass - `make check` passes; applying branch tests at the merge base and running `uv run python -m unittest discover -s tests -p test_cli.py` fails on unrecognized `--attach`.
2: pass - `make check` passes; the same merge-base run fails the strengthened bad-path test because the expected file-reading error is absent.
3: pass - `README.md` and integration step 4 mention `--attach`; the same merge-base test run fails the instructions assertion.

## Summary

Added repeatable capture attachments and documentation. Strengthened the bad-path test after review to require the underlying file-reading errors; verified it fails at the merge base and passes with the implementation. make check passes (62 tests).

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
- 2026-11-27T12:03:27Z vivid-dusky-stoat: changed acceptance criteria, notes
- 2026-11-27T12:03:27Z vivid-dusky-stoat review → doing
- 2026-11-27T12:05:28Z vivid-bronze-toad: wrote the plan
- 2026-11-27T12:06:30Z vivid-bronze-toad: changed notes
- 2026-11-27T12:06:32Z vivid-bronze-toad: changed summary
- 2026-11-27T12:06:48Z vivid-bronze-toad doing → review
- 2026-11-27T12:08:30Z tidy-hazel-jay: changed notes; ticked acceptance criteria
- 2026-11-27T12:08:30Z tidy-hazel-jay review → done
