---
title: Add read-only `sump list` and `sump show` commands
status: cold-read
labels:
  - cli
priority: medium
difficulty: medium
created: 2026-11-27
---

## Description

An agent that only needs to see what went wrong has to run `sump claim`, which takes ownership. On 2026-11-26 an agent tried `sump list chitty`, got `invalid choice: 'list'`, and reran five minutes of checks instead. Add two read-only commands to `src/sump/cli.py`, implemented in a new `src/sump/_inspect.py`. Stub its exported names first so tests fail independently.

- `sump list PROJECT` prints `{"schema_version": 1, "project": ..., "occurrences": [...]}`. Each record has `occurrence_id`, `captured_at`, `state` (`pending`, `claimed` or `acknowledged`) and `summary`. Records are newest first and capped at a module constant `LIST_LIMIT = 20`.
- `sump show PROJECT OCCURRENCE_ID` prints `schema_version`, `project`, `state` and the same record a claim returns. Reuse `_read_occurrence` in `src/sump/_claims.py`, which gives `occurrence_id`, `captured_at`, `envelope_headers`, `event` and `attachments`. An unknown ID raises `FileNotFoundError`, as `sump acknowledge` does for an unknown claim.
- `summarize_event(event) -> str` is a pure function. For an exception event it returns `Type: value` of the last entry in `event["exception"]["values"]`; otherwise it returns `event["message"]` or `event["logentry"]["message"]`.

Read the registry under `ProjectRegistry.claim_lock()` so a concurrent claim cannot move files mid-read. Never call the recovery or expiry helpers, because they move files. Skip `staging/` and `expired/`: `expired/` holds only claim metadata, and staged envelopes return to pending on the next claim. The project stays in the command because the registry is stored per project.

Fit both commands into `--instructions` (`src/sump/_instructions.py`) as one line under "Process errors", within the 65-line cap in `tests/test_cli.py`, by tightening existing wording.

No property test: `summarize_event` has a small fixed set of event shapes (exception, `message`, `logentry`), and each one is tested directly.

## Acceptance Criteria

- [ ] `sump list PROJECT` returns at most `LIST_LIMIT` records newest first, drawn from pending occurrences, the active claim and acknowledged claims, each with the right `state` and `summary`
- [ ] `sump show PROJECT OCCURRENCE_ID` returns the claim-format record plus `state`; an unknown ID exits non-zero with a traceback
- [ ] Neither command changes the registry: the files under the state root, apart from `project.lock`, are identical before and after
- [ ] `--instructions` and `README.md` describe both commands

## History

- 2026-11-27T10:59:26Z golden-khaki-heron → backlog
- 2026-11-27T10:59:27Z golden-khaki-heron: changed notes
- 2026-11-27T10:59:45Z golden-khaki-heron backlog → planning
- 2026-11-27T11:01:47Z golden-khaki-heron: replaced notes; changed title, labels, priority, difficulty, description, acceptance criteria
- 2026-11-27T11:01:47Z golden-khaki-heron planning → cold-read
