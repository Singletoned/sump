---
title: Sump groups errors from different sources into one group
status: planning
labels:
  - claims
  - owner:plan-loop
priority: medium
created: 2026-12-17
moved_from: TASK-S76JNZ
---

## Description

In circuitry on 2026-12-09, two different scraper failures were claimed as one group with count 2. Both raised `ValueError` from `datetime.strptime` inside `circuitry.dates.parse_local`, with different messages and source tags. The claim showed only the newest occurrence's tag and message, so one broken source was invisible until it was cross-checked against `reports/scrape-coverage.md`.

This is `group_key` (`src/sump/_grouping.py`) working as designed: the key is the exception type plus the module and function of the last in-app frame, ignoring the exception value and tags, like Sentry. The real problem is that a claim group (`_claim_response` in `src/sump/_claims.py`) shows only its newest occurrence, so differences inside a group are hidden.

Callers can already split groups with `scope.fingerprint` (for example `["{{ default }}", source]`), but the README does not say so.

Related: TASK-44 (compact claim output) changes the same group record.

## Questions

- [x] How should a claim show differences inside a group? A) list the distinct exception values and tags in each group, with counts, and document `scope.fingerprint` in the README (recommended: nothing is hidden and groups stay stable); B) only document `scope.fingerprint` and fix it in circuitry; C) add the exception value to `group_key` (splits groups whenever a message contains data such as dates).

  A: list the distinct exception values and tags in each group, with counts, and document `scope.fingerprint` in the README.

## Notes

### 2026-12-17T18:45:24Z friendly-dusky-dormouse

Suggestion origin: circuitry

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
