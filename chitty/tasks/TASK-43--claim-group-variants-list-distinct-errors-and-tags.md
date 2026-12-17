---
title: Claim group `variants` list distinct errors and tags
status: done
labels:
  - claims
priority: medium
created: 2026-12-17
moved_from: TASK-S76JNZ
---

## Description

When different errors share a group, a claim hides all but one of them. In circuitry on 2026-12-09, two scraper sources failed with `ValueError` from `datetime.strptime` inside `circuitry.dates.parse_local`, with different messages and `source` tags. `group_key` (`src/sump/_grouping.py`) put them in one group, as designed: it uses the exception type and the last in-app frame, like Sentry. The claim group (`_claim_response` in `src/sump/_claims.py`) shows only its newest `occurrence`, so one broken source was invisible.

Add a `variants` list to every claim group. Each variant is one distinct pair of event summary and tags in the group:

- `summary`: the string `summarize_event` (`src/sump/_events.py`) gives for the event, as `sump list` shows (for example `ValueError: time data '...' does not match format '...'`).
- `tags`: the event's `tags` as a JSON object, `{}` when the event has none. Any other `tags` value raises an error, which stops claims for that project until the event is removed. This is intended: the Python SDK and `sump capture` only produce objects.
- `count`: how many occurrences in the group have that pair.

Variants are ordered by their first occurrence in the group. Build them in a pure function that tests can call directly with a list of events.

Also update:

- `README.md`: add `variants` to the example claim and the "Claim schema version 2" field list, and say how a caller splits groups with Sentry's `scope.fingerprint`, for example `["{{ default }}", source]` (`group_key` replaces `{{ default }}` with the default group).
- `src/sump/_instructions.py`: tell agents to read `variants` to see every distinct error in a group. The output must stay within the 65-line cap that `tests/test_cli.py` enforces (it is at 65 lines now), so reword rather than add lines.

The claim stays schema version 2: the change only adds a field. `group_key`, claim selection, and the `occurrence` field stay as they are.

Out of scope: compact claim output (TASK-44, which reshapes the same group record and should keep `variants`), and changing how events are grouped.

## Acceptance Criteria

- [ ] A Hypothesis property test in `tests/test_claims.py` (for example `VariantTests`) calls the pure variants function with generated lists of events that vary in exception value, message, and tags (present or absent). It shows that each distinct summary-and-tags pair appears exactly once, counts add up to the number of events, each count matches the events with that pair, and order follows first appearance. A separate example shows that a non-object `tags` value raises an error.
- [ ] A test in `tests/test_claims.py` `ClaimTests` stores two occurrences that share a group but differ in exception value and tags, runs `sump claim`, and shows the group's `variants` lists both, each with count 1.
- [ ] `README.md` documents `variants` in the example and schema section, and explains splitting groups with `scope.fingerprint`; `sump --instructions` mentions `variants` and `make check` passes.

## Questions

- [x] How should a claim show differences inside a group? A) list the distinct exception values and tags in each group, with counts, and document `scope.fingerprint` in the README (recommended: nothing is hidden and groups stay stable); B) only document `scope.fingerprint` and fix it in circuitry; C) add the exception value to `group_key` (splits groups whenever a message contains data such as dates).

  A: list the distinct exception values and tags in each group, with counts, and document `scope.fingerprint` in the README.

## Plan

Build ordered summary-and-tags variants from group events, validate tags, add property and claim integration tests, and update claim documentation and instructions. Run formatting and checks before handoff.

## Notes

### 2026-12-17T18:45:24Z friendly-dusky-dormouse

Suggestion origin: circuitry

### 2026-12-17T20:46:49Z daring-russet-kestrel

Before implementation, uv run python -m unittest tests.test_claims fails: event_variants cannot be imported. The project setup uses the configured shared uv environment rather than a local .venv.

### 2026-12-17T20:46:59Z daring-russet-kestrel

Before wiring variants into claims, the integration test fails with KeyError: variants; the property and invalid-tags tests pass against the new pure function.

### 2026-12-17T20:50:48Z youthful-russet-otter

Reviewed: implementation and complete diff meet the criteria.
1: pass - `make check` passes; on the base, `uv run python -m unittest tests.test_claims.VariantTests` fails to import `event_variants`. With the implementation and a count-increment fault, the property test fails with `AssertionError: 1 != 2`.
2: pass - `make check` passes the claim integration test; on the base, `uv run python -m unittest tests.test_claims.ClaimTests.test_claim_includes_distinct_group_variants` fails with `KeyError: 'variants'`.
3: pass - inspected README and instructions; `make check` passes all 83 tests, including the instructions line cap.

## Summary

Claim groups now include first-seen summary and tags variants with counts; invalid tags fail explicitly. Added property and CLI integration tests, fingerprint guidance, and agent instructions. make check passes (83 tests).

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:24Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:24Z friendly-dusky-dormouse: changed labels, priority
- 2026-12-17T18:46:24Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:47Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:46:48Z friendly-dusky-dormouse: changed questions
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-S76JNZ
- 2026-12-17T18:52:06Z friendly-dusky-dormouse: changed questions
- 2026-12-17T19:08:49Z plan-loop: changed owner
- 2026-12-17T19:08:49Z plan-loop to-plan → planning
- 2026-12-17T19:09:37Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:09:41Z plan-loop: changed title
- 2026-12-17T19:09:43Z plan-loop planning → cold-read
- 2026-12-17T19:10:22Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:10:22Z plan-loop cold-read → to-approve
- 2026-12-17T19:10:43Z plan-loop: changed owner
- 2026-12-17T20:39:10Z human to-approve → todo
- 2026-12-17T20:45:50Z daring-russet-kestrel todo → doing
- 2026-12-17T20:46:09Z daring-russet-kestrel: ran work with agent_command
- 2026-12-17T20:46:17Z daring-russet-kestrel: wrote the plan
- 2026-12-17T20:46:49Z daring-russet-kestrel: changed notes
- 2026-12-17T20:46:59Z daring-russet-kestrel: changed notes
- 2026-12-17T20:47:36Z daring-russet-kestrel: changed summary
- 2026-12-17T20:47:50Z daring-russet-kestrel: changed owner
- 2026-12-17T20:47:50Z daring-russet-kestrel doing → review
- 2026-12-17T20:49:27Z youthful-russet-otter: ran review with agent_command
- 2026-12-17T20:50:48Z youthful-russet-otter: changed notes
- 2026-12-17T20:50:48Z youthful-russet-otter review → done
