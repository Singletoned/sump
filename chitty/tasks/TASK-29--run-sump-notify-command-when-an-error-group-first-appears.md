---
title: Run `SUMP_NOTIFY_COMMAND` when an error group first appears
status: cold-read
labels:
  - notifications
priority: medium
difficulty: medium
depends_on:
  - TASK-26
  - TASK-31
created: 2026-10-26
---

## Description

Captured errors are invisible until someone runs `sump claim`. Circuitry now records skipped scraper failures in Sump, so a person or agent needs to hear about them. The user chose a hook command that notifies once per group per collection cycle.

When `SUMP_NOTIFY_COMMAND` is set, `ProjectRegistry.store` (`src/sump/_registry.py`) does the following after an occurrence is durably pending:
1. It computes `group_key(event)` (TASK-26, `src/sump/_grouping.py`).
2. It creates `projects/<slug>/notified/<group_key>` with `O_CREAT | O_EXCL`. Only the writer that creates the marker goes on to notify, so concurrent writers notify once.
3. It runs the command, split with `shlex.split` and no shell, with JSON on stdin: `{schema_version: 1, project, group_key, occurrence_id, captured_at, summary}`. `summary` comes from `summarize_event` (TASK-31). The run waits for at most a module constant `NOTIFY_TIMEOUT_SECONDS = 10`.
4. If the command exits non-zero or times out, store removes the marker and raises. The occurrence stays pending.

When a claim is acknowledged (`_acknowledge_claim_locked` in `src/sump/_claims.py`), remove the marker of each of the claim's groups that has no occurrence left in pending. That re-arms the notification for the group's next occurrence.

The command runs wherever the event is stored: in the application process, or in `sump serve` (TASK-28) for containers. Reject an empty `SUMP_NOTIFY_COMMAND` where it is read. Notification is configured by a human, so it goes in `README.md` and stays out of `--instructions`.

No property test: the behaviour is process and filesystem state across a small fixed set of scenarios.

## Acceptance Criteria

- [ ] With `SUMP_NOTIFY_COMMAND` set to a script that appends its stdin to a file, capturing one error three times (including from concurrent writer processes) runs the command once with the documented JSON, and an error in a different group runs it again
- [ ] After the claim containing a group is acknowledged, the next occurrence of that group notifies again; while an earlier occurrence of the group is pending or claimed, it does not
- [ ] A command that exits non-zero or exceeds `NOTIFY_TIMEOUT_SECONDS` makes the capture raise and leaves the occurrence pending, and the next occurrence of that group retries the notification
- [ ] `README.md` describes `SUMP_NOTIFY_COMMAND` and its JSON

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:41Z golden-khaki-heron todo → planning
- 2026-11-27T11:03:09Z golden-khaki-heron: replaced notes; changed title, difficulty, dependencies, description, acceptance criteria
- 2026-11-27T11:03:09Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:03:17Z golden-khaki-heron: changed description
