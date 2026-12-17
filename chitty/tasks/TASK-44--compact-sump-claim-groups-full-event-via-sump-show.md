---
title: Compact `sump claim` groups; full event via `sump show`
status: done
labels:
  - claims
priority: medium
depends_on:
  - TASK-43
created: 2026-12-17
moved_from: TASK-ZQSGN8
---

## Description

On 2026-12-10, `sump claim circuitry` returned 863 KB of JSON for 2 error groups, mostly breadcrumbs. Each claim group (`_claim_response` in `src/sump/_claims.py`) carries `occurrence`, the newest occurrence's full record: the whole Sentry event, envelope headers, and Base64 attachment contents. `sump show PROJECT OCCURRENCE_ID` (`src/sump/_inspect.py`) already prints one occurrence in full.

Make each group's `occurrence` a compact summary instead, with no flag. Build it in a pure function that tests call with the record `_read_occurrence` returns. The compact record has exactly these keys:

- `occurrence_id` and `captured_at`, as today.
- `message`: the event's `logentry.formatted`, `logentry.message`, or `message`, in that order, or `null`.
- `exception`: `{"type", "value"}` of the last entry in `exception.values`, as `group_key` uses, with `value` `null` when absent; `null` when `exception.values` is missing or empty.
- `frames`: the last 5 (a module constant) frames of that exception's stack trace, oldest first, each keeping only `module`, `filename`, `function`, `lineno`, `in_app`, and `context_line` where the frame has them; `[]` with no exception or no frames.
- `tags`: the event's `tags` object, `{}` when absent; other values raise, as in TASK-43.
- `attachments`: each attachment's `filename` and `content_type`, without `content_base64`.

Everything else is left out; agents run `sump show` for it.

Bump the claim `SCHEMA_VERSION` from 2 to 3, since fields are removed. Claim metadata on disk does not change, so an active claim is redelivered in the new shape. The group's other fields, including `variants` from TASK-43, stay as they are.

Also update:

- `README.md`: the claim example and the claim schema section (renamed to version 3), pointing to `sump show`.
- `src/sump/_instructions.py`: tell agents to read the compact `occurrence` and `variants`, and to run `sump show` when they need the full event or attachments. Output must stay within the 65-line cap `tests/test_cli.py` enforces; reword rather than add lines.
- `scripts/smoke_installed.py` and existing tests that read `group["occurrence"]["event"]` or expect schema version 2; checks that need full event fields (such as `contexts` or `sequence`) use `sump show`.

Out of scope: the notification payload, `sump list` and `sump show` output, claim selection, grouping.

## Acceptance Criteria

- [x] A Hypothesis property test in `tests/test_claims.py` (for example `CompactOccurrenceTests`) calls the pure compact function with generated occurrence records that vary breadcrumbs, contexts, extra, envelope headers, `content_base64`, tags (present or absent), message and logentry, exception (present or absent), and frame count (0 to 20, with extra frame fields such as `vars`). It shows that the result has exactly the listed keys, that `frames` equals the last `min(5, n)` frames reduced to the kept fields, and that changing only left-out fields does not change the result.
- [x] A test in `tests/test_claims.py` `ClaimTests` stores an occurrence with many breadcrumbs and an attachment, runs `sump claim`, and shows `schema_version` 3, a group `occurrence` with no `event`, `envelope_headers` or `content_base64`, and that `sump show` with that `occurrence_id` still prints the full event, breadcrumbs included.
- [x] `README.md` documents claim schema version 3 and the compact `occurrence`, `sump --instructions` points agents to `sump show` for the full event, and `make check` and `make smoke` pass.

## Questions

- [x] Should `sump claim` print the compact summary by default, with `sump show <occurrence_id>` for the full event (recommended: agents are the main users and no flag is added), or keep today's output and add a `--summary` flag?

  Compact summary by default, with `sump show <occurrence_id>` for the full event; no flag.

## Plan

Implement a pure compact occurrence projection and schema version 3; add property and CLI coverage, adapt existing full-event consumers to show, update documentation and instructions, then run formatting, checks and smoke.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: circuitry

### 2026-12-17T21:06:35Z eager-white-newt

Decided: empty formatted or logentry messages fall through to the next message source, consistent with existing event summaries. Before-fix evidence: running the claim tests against the original claims module with an identity compact function failed, including schema version 2 instead of 3 and the projection property.

### 2026-12-17T21:10:11Z jolly-navy-toad

Reviewed: compact claim projection and full-event access meet the criteria.
1: pass - `uv run python -m unittest tests.test_claims.CompactOccurrenceTests` passed; applying the test diff to the base with an identity projection failed `test_projection_ignores_large_fields` on the incorrect keys.
2: pass - `uv run python -m unittest tests.test_claims.ClaimTests.test_claim_command_returns_versioned_event_and_attachment_json` passed; the same test on the base failed with `AssertionError: 2 != 3`.
3: pass - README and instructions describe schema 3 and show; sequential `make check` and `make smoke` passed. Initially both checks failed `tests.test_server.ServerTests.test_event_and_non_event` with `KeyError: 'message'` while detached base worktree setup and checks ran concurrently; the same input subsequently passed. The shared environment cross-worktree issue is filed as TASK-JSZNFM.

## Summary

Claim responses now use schema 3 with compact occurrences; full events and attachments remain available through show. Updated property and CLI tests, documentation, instructions, and installed-wheel smoke. make check and make smoke pass.

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:24Z friendly-dusky-dormouse: changed labels, priority
- 2026-12-17T18:46:24Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:48Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:46:48Z friendly-dusky-dormouse: changed questions
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-ZQSGN8
- 2026-12-17T18:52:06Z friendly-dusky-dormouse: changed questions
- 2026-12-17T19:11:44Z plan-loop: changed owner
- 2026-12-17T19:11:44Z plan-loop to-plan → planning
- 2026-12-17T19:12:32Z plan-loop: changed title, dependencies, description
- 2026-12-17T19:12:47Z plan-loop: changed acceptance criteria
- 2026-12-17T19:12:53Z plan-loop: changed description
- 2026-12-17T19:12:58Z plan-loop: changed description
- 2026-12-17T19:12:59Z plan-loop planning → cold-read
- 2026-12-17T19:13:03Z plan-loop: changed description
- 2026-12-17T19:23:00Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:23:05Z plan-loop: changed description
- 2026-12-17T19:23:09Z plan-loop: changed description
- 2026-12-17T19:23:14Z plan-loop cold-read → to-approve
- 2026-12-17T19:23:38Z plan-loop: changed owner
- 2026-12-17T20:39:45Z human to-approve → todo
- 2026-12-17T21:04:22Z eager-white-newt todo → doing
- 2026-12-17T21:04:35Z eager-white-newt: ran work with agent_command
- 2026-12-17T21:04:44Z eager-white-newt: wrote the plan
- 2026-12-17T21:06:35Z eager-white-newt: changed notes
- 2026-12-17T21:06:56Z eager-white-newt: changed summary
- 2026-12-17T21:07:09Z eager-white-newt: changed owner
- 2026-12-17T21:07:09Z eager-white-newt doing → review
- 2026-12-17T21:08:27Z jolly-navy-toad: ran review with agent_command
- 2026-12-17T21:10:11Z jolly-navy-toad: changed notes; ticked acceptance criteria
- 2026-12-17T21:10:11Z jolly-navy-toad review → done
