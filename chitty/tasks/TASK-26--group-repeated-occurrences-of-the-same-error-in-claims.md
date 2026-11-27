---
title: Group repeated occurrences of the same error in claims
status: done
labels:
  - claims
priority: medium
difficulty: medium
depends_on:
  - TASK-34
created: 2026-10-26
---

## Description

Each captured occurrence is a separate claim entry. An error that recurs on every run (for example, circuitry's daily scrape of a site that stays broken) arrives as many entries, and `--instructions` asks agents to deduplicate by hand. Group claims by `group_key` (TASK-34).

Make these changes in `src/sump/_claims.py`:
- **Selection.** Read every pending envelope, which is fine at local scale, and compute its key. Order groups by their oldest occurrence, using filename order, which is capture order. Take the first `CLAIM_LIMIT` groups and every pending occurrence of each. A claim's size is therefore unbounded, by design.
- **Response.** Use `SCHEMA_VERSION = 2` in the claim and empty-claim responses, with `groups` replacing `occurrences`. Each group is `{group_key, count, first_captured_at, last_captured_at, occurrence_ids, occurrence}`. `count` is the number of occurrences in this claim. `occurrence` is today's record for the newest occurrence, by greatest filename. An empty claim has `"groups": []`. Build groups only in `_claim_response`, so redelivery, acknowledgement and expiry keep a single code path. Update the `claim_project` docstring.
- **On disk.** Keep `claim.json` as it is under a new `CLAIM_METADATA_VERSION = 1`, which both the write and the check in `_read_active_claim` use. The acknowledgement response keeps `schema_version` 1.

Update every consumer of `occurrences`: `tests/`, `scripts/smoke_installed.py`, `README.md` and `src/sump/_instructions.py`. Reword the instructions in place with no net new lines, because TASK-31 uses the one spare line under the 65-line cap. In `PROJECT.md`, drop grouping and deduplication from the non-goals and the key features.

Out of scope: `sump list` and `sump show` (TASK-31) stay per occurrence.

No new property test: TASK-34 covers the key. Criterion 1's invariants are checked over a fixture that mixes several groups.

## Acceptance Criteria

- [ ] `sump claim` returns schema version 2: its groups are in order of their oldest occurrence, one per key, at most `CLAIM_LIMIT` of them, each holding every pending occurrence of its key, with `count == len(occurrence_ids)` and no occurrence in two groups
- [ ] An active claim whose `claim.json` was written before this change is still redelivered, acknowledged and expired
- [ ] Regression tests: acknowledging a grouped claim retains all of its occurrences; after expiry, with a new occurrence also pending, the next claim regroups them all
- [ ] `--instructions` describes `groups` and no longer contains "deduplicate"

## Plan

Select the oldest distinct keys while reading all pending envelopes, preserve version 1 metadata and acknowledgements, and construct version 2 groups in the shared response path. Update consumers and documentation, with coverage for mixed groups, legacy claims, acknowledgement and expiry.

## Notes

Decided: inspection schema remains version 1 independently of claim responses, because list and show are out of scope.

Before-change checks: the mixed-group test fails with KeyError groups against the previous claims module; the instructions test fails against the previous instructions module. Regression coverage exercises version 1 metadata, acknowledgement retention and expiry regrouping.

Reviewed: `make check` and `make smoke` pass.
1: pass - mixed-group and limit test passes; running `test_claims.ClaimTests.test_groups_include_late_repeats_beyond_group_limit` against merge-base code fails with `KeyError: 'groups'`.
2: pass - version 1 metadata redelivery and acknowledgement test and expiry tests pass; `test_claims.ClaimTests.test_version_one_metadata_redelivers_and_acknowledges_all_group_members` against merge-base code fails with `KeyError: 'groups'`. Metadata format and expiry path remain compatible.
3: pass - grouped acknowledgement retention and expiry regrouping regression tests pass in `make check`.
4: pass - instructions test passes; `test_cli.CommandLineTests.test_instructions_need_no_project_and_cover_the_agent_workflow` against merge-base code fails because `"groups": []` is absent.

## Summary

Claims return oldest-first error groups with all matching pending occurrences and version 2 responses. Version 1 claim metadata and acknowledgements remain compatible; list and show retain their schema. Updated documentation, instructions, consumers and regression coverage. make check and make smoke passed.

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:35Z golden-khaki-heron todo → planning
- 2026-11-27T11:02:14Z golden-khaki-heron: replaced notes; changed difficulty, description, acceptance criteria
- 2026-11-27T11:02:14Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:05:39Z golden-khaki-heron: changed difficulty, dependencies, description, acceptance criteria
- 2026-11-27T11:05:39Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:07:03Z golden-khaki-heron: changed description
- 2026-11-27T12:35:54Z eager-jade-kestrel todo → doing
- 2026-11-27T12:36:20Z eager-jade-kestrel: wrote the plan
- 2026-11-27T12:37:55Z eager-jade-kestrel: changed notes
- 2026-11-27T12:40:14Z eager-jade-kestrel: changed notes
- 2026-11-27T12:40:19Z eager-jade-kestrel: changed summary
- 2026-11-27T12:40:33Z eager-jade-kestrel doing → review
- 2026-11-27T12:43:39Z mellow-coral-wren: changed notes
- 2026-11-27T12:43:39Z mellow-coral-wren review → done
