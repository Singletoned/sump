---
title: Add read-only `sump list` and `sump show` commands
status: done
labels:
  - cli
priority: medium
difficulty: medium
created: 2026-11-27
---

## Description

An agent that only needs to see what went wrong has to run `sump claim`, which takes ownership. On 2026-11-26 an agent tried `sump list chitty`, got `invalid choice: 'list'`, and reran five minutes of checks instead. Add two read-only commands to `src/sump/cli.py`, implemented in a new `src/sump/_inspect.py` (stub its names first). The output is compact JSON, formatted as `claim` does.

- `sump list PROJECT` prints `{"schema_version": 1, "project", "occurrences": [...]}`. Each record has `occurrence_id`, `captured_at`, `state` (`pending`, `claimed` or `acknowledged`) and `summary`, and records are newest first, capped at a module constant `LIST_LIMIT = 20`.
  - Collect the envelope paths in `pending/`, `claimed/*/` and `acknowledged/*/`, and sort them together by `captured_at` from `_parse_occurrence_filename` (`src/sump/_claims.py`).
  - Read only the newest `LIST_LIMIT` with `_read_occurrence`. Do not call `_read_active_claim`, which reads every envelope.
  - An expired claim that has not yet been recovered is listed as `claimed`.
- `sump show PROJECT OCCURRENCE_ID` prints `schema_version`, `project`, `state` and the record `_read_occurrence` returns.
  - It searches those same directories for the parsed 32-character ID.
  - An unknown ID raises `FileNotFoundError`, as `sump acknowledge` does for an unknown claim. An ID found twice raises `RegistryCorruptionError`.
- `summarize_event(event) -> str` is a pure function in a new `src/sump/_events.py` that imports nothing from the rest of Sump, so `_registry.py` can use it (TASK-29) without an import cycle. For an exception, it returns `Type: value` from the last entry in `event["exception"]["values"]`, or just `Type` when the value is empty. Otherwise it returns `event["logentry"]["formatted"]`, falling back to `event["logentry"]["message"]`, and then `event["message"]`. It raises `ValueError` when none of these is present.

Read under `ProjectRegistry.claim_lock()` so a concurrent claim cannot move files mid-read. Never call the recovery or expiry helpers, because they move files. Skip `staging/` and `expired/`.

Add one line naming both commands under "Process errors" in `src/sump/_instructions.py`, within the 65-line cap in `tests/test_cli.py`, which currently leaves one line spare. Also describe both commands in `README.md`.

No property test: `summarize_event` handles a small fixed set of event shapes, each tested directly.

## Acceptance Criteria

- [ ] `sump list PROJECT` returns at most `LIST_LIMIT` records, newest first across pending, claimed and acknowledged occurrences, each with the right `state` and `summary`
- [ ] `sump show PROJECT OCCURRENCE_ID` returns the claim-format record plus `state`; an unknown ID raises `FileNotFoundError`
- [ ] Against a fixture with pending occurrences, an already-expired active claim, a populated `staging/` directory and an acknowledged claim, neither command changes any file path or content under the state root, apart from `project.lock`
- [ ] `summarize_event` returns the documented text for an exception (with and without a value), a `logentry` event and a `message` event, and raises `ValueError` for an event with none of them
- [ ] `--instructions` names both commands

## Plan

Add isolated event summarization and locked read-only occurrence inspection, wire JSON CLI commands, and cover ordering, state, immutability, errors and instructions with tests; update README and run project checks.

## Notes

Decided: show output record placement -> top-level fields alongside state, because this matches the claim occurrence record plus the requested schema and project fields.

Baseline verification: new inspection tests fail on the original checkout because the event and inspection modules are absent; the instructions assertion also fails. The full suite passes with the implementation.

Reviewed: `make check` passes (65 tests); the complete diff and README were inspected.
1: pass - `test_inspect.py` checks mixed states, ordering, summaries and the 20-read limit; on the merge base its test import fails with `ModuleNotFoundError: No module named 'sump._events'`.
2: pass - `test_inspect.py` checks show records, missing IDs and duplicate IDs; the same merge-base test import fails without the new modules.
3: pass - `test_inspect.py` snapshots the state tree around both commands with expired claimed, acknowledged, pending and staging data; the same merge-base test import fails without the new modules.
4: pass - `EventSummaryTests.test_event_shapes` covers exception, logentry, message and missing cases; its merge-base import fails without `sump._events`.
5: pass - `test_cli.py` checks both instruction strings; on the merge base `python -m unittest discover -s tests -p 'test_cli.py'` fails on the missing list instruction.

## Summary

Added locked, read-only list and show commands, event summaries, documentation and tests covering ordering, limits, states, duplicate IDs and unchanged state. make check passes.

## History

- 2026-11-27T10:59:26Z golden-khaki-heron → backlog
- 2026-11-27T10:59:27Z golden-khaki-heron: changed notes
- 2026-11-27T10:59:45Z golden-khaki-heron backlog → planning
- 2026-11-27T11:01:47Z golden-khaki-heron: replaced notes; changed title, labels, priority, difficulty, description, acceptance criteria
- 2026-11-27T11:01:47Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:04:58Z golden-khaki-heron: changed description, acceptance criteria
- 2026-11-27T11:04:58Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:07:00Z golden-khaki-heron: changed description
- 2026-11-27T12:09:51Z kind-pearl-falcon todo → doing
- 2026-11-27T12:10:31Z kind-pearl-falcon: wrote the plan
- 2026-11-27T12:11:15Z kind-pearl-falcon: changed notes
- 2026-11-27T12:12:44Z kind-pearl-falcon: changed notes
- 2026-11-27T12:12:45Z kind-pearl-falcon: changed summary
- 2026-11-27T12:12:58Z kind-pearl-falcon doing → review
- 2026-11-27T12:14:50Z zesty-yellow-stoat: changed notes
- 2026-11-27T12:14:50Z zesty-yellow-stoat review → done
