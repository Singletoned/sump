---
title: Run `SUMP_NOTIFY_COMMAND` when an error group first appears
status: done
labels:
  - notifications
priority: medium
difficulty: medium
depends_on:
  - TASK-31
  - TASK-34
created: 2026-10-26
---

## Description

Captured errors are invisible until someone runs `sump claim`. Circuitry now records skipped scraper failures in Sump, so a person or agent needs to hear about them. The user chose a hook command that notifies once per group per collection cycle.

When `SUMP_NOTIFY_COMMAND` is set (an empty value is rejected where it is read), `ProjectRegistry.store` (`src/sump/_registry.py`) does the following after an occurrence is durably pending:
1. It computes `group_key(event)` (TASK-34).
2. It creates `projects/<slug>/notified/<group_key>` with `O_CREAT | O_EXCL` and `FILE_MODE`. The `notified/` directory is created like the other private directories. Only the writer that creates the marker notifies, so concurrent writers notify once.
3. It runs the command, split with `shlex.split` and no shell, with JSON on stdin: `{schema_version: 1, project, group_key, occurrence_id, captured_at, summary}`. `summary` comes from `summarize_event` in `src/sump/_events.py` (TASK-31). An event that `group_key` or `summarize_event` rejects makes `store` raise after the occurrence is stored, which is intentionally loud. The run waits for at most a module constant `NOTIFY_TIMEOUT_SECONDS = 10`.
4. If the command exits non-zero or times out, store removes the marker (`missing_ok=True`) and raises. The occurrence stays stored.

When a claim is acknowledged (`_acknowledge_claim_locked` in `src/sump/_claims.py`), remove the markers of all the claim's groups, computing keys from its envelopes. Occurrences of those groups captured while the claim was open do not notify. The next claim delivers them, and the group notifies again on its next occurrence. The store path takes no lock, so a race with acknowledgement costs at most one extra notification, never a lost occurrence.

A failure propagates from direct capture calls and from `sump capture`, as storage failures already do (`tests/test_sentry_contract.py`). Integrations such as `logging` swallow it, as they swallow storage errors. The command runs wherever the event is stored: in the application process, or in `sump serve` (TASK-28) for containers. Notification is configured by a human, so it goes in `README.md` and stays out of `--instructions`.

No property test: the behaviour is process and filesystem state across a small fixed set of scenarios.

## Acceptance Criteria

- [x] With `SUMP_NOTIFY_COMMAND` set to a script that appends its stdin to a file, capturing one error three times (including from concurrent writer processes, using `multiprocessing`) runs the command once with the documented JSON; an error in a different group runs it again
- [x] After the claim containing a group is acknowledged, the next occurrence of that group notifies again
- [x] When the command exits non-zero or exceeds `NOTIFY_TIMEOUT_SECONDS`, a direct `sentry_sdk.capture_message` raises, the occurrence stays stored, and the next occurrence of that group retries the notification
- [x] `README.md` describes `SUMP_NOTIFY_COMMAND` and its JSON

## Plan

Add exclusive per-group notification markers after durable storage, run the configured argv with JSON stdin, clear markers on failure and acknowledgement, and cover concurrent writers, retries, claim cycles and configuration in tests and README.

## Notes

Baseline verification: notification tests fail against the original registry and claims implementation; the completed implementation passes make check (80 tests). The first format run reported a lint error, fixed before rerunning format and checks.

Reviewed: complete diff inspected; `make check` passes 80 tests.
1: pass - `test_concurrent_groups_and_acknowledgement` passes; applying tests to merge-base and running `python -m unittest discover -s tests -p test_notifications.py` fails with missing notification output.
2: pass - the same test passes; removing marker cleanup in a temporary worktree makes it fail with `AssertionError: 2 != 3`.
3: pass - `test_failed_command_retries_and_keeps_occurrences` passes; on merge-base with the timeout constant supplied, both subtests fail with `CalledProcessError not raised` and `TimeoutExpired not raised`.
4: pass - `README.md` documents the command, JSON fields, timeout, retries and acknowledgement cycle.

## Summary

Implemented exclusive group notification hooks, acknowledgement reset, retry on failure, documentation, and multiprocessing and failure tests. make check passes.

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:41Z golden-khaki-heron todo → planning
- 2026-11-27T11:03:09Z golden-khaki-heron: replaced notes; changed title, difficulty, dependencies, description, acceptance criteria
- 2026-11-27T11:03:09Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:03:17Z golden-khaki-heron: changed description
- 2026-11-27T11:05:41Z golden-khaki-heron: changed dependencies, description, acceptance criteria
- 2026-11-27T11:05:41Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:07:01Z golden-khaki-heron: changed description
- 2026-11-27T12:45:16Z kind-umber-raven todo → doing
- 2026-11-27T12:45:45Z kind-umber-raven: wrote the plan
- 2026-11-27T12:47:40Z kind-umber-raven: changed notes
- 2026-11-27T12:47:43Z kind-umber-raven: changed summary
- 2026-11-27T12:48:12Z kind-umber-raven doing → review
- 2026-11-27T13:17:40Z nimble-navy-heron: changed notes; ticked acceptance criteria
- 2026-11-27T13:17:40Z nimble-navy-heron review → done
