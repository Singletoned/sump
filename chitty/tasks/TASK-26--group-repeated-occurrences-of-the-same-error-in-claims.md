---
title: Group repeated occurrences of the same error in claims
status: cold-read
labels:
  - claims
priority: medium
difficulty: high
created: 2026-10-26
---

## Description

Each captured occurrence is a separate claim entry. An error that recurs on every run (for example, circuitry's daily scrape of a site that stays broken) arrives as many entries, and `--instructions` asks agents to deduplicate by hand.

Add a pure function `group_key(event) -> str` in a new `src/sump/_grouping.py`, and stub it first so tests fail independently. It returns a SHA-256 hex digest, so the key is safe to use as a filename (TASK-29 does). The digest is taken over:
- the caller's `event["fingerprint"]` (from `scope.fingerprint`) when present, with each `{{ default }}` entry replaced by the default key; otherwise
- the default key. For an exception, that is the type of the last entry in `event["exception"]["values"]` plus the module (or filename) and function of its innermost `in_app` frame, falling back to the innermost frame. Line numbers are left out so that edits do not split groups. For a message, it is `event["logentry"]["message"]` or `event["message"]`.

In `src/sump/_claims.py`, a claim takes the groups of the oldest pending occurrences, up to `CLAIM_LIMIT` groups, together with every pending occurrence of those groups. The response is `SCHEMA_VERSION = 2` and replaces `occurrences` with `groups`. Each group is `{group_key, count, first_captured_at, last_captured_at, occurrence_ids, occurrence}`, where `occurrence` is today's record for the latest occurrence. An empty claim has `"groups": []`.

Keep the on-disk `claim.json` format unchanged under its own constant, `CLAIM_METADATA_VERSION = 1`, so active claims on disk stay readable. Groups are computed only when the response is built, which leaves the acknowledge, expire and recover paths unchanged.

Update every consumer of `occurrences`: `tests/` (claims, acknowledgement, expiry, CLI, concurrent writers and collectors), `scripts/smoke_installed.py`, `README.md` and `src/sump/_instructions.py`. In `PROJECT.md`, drop grouping and deduplication from the non-goals and key features; prioritizing errors and converting them into tickets remain non-goals. Add `hypothesis` to the `dev` dependency group.

Out of scope: `sump list` and `sump show` (TASK-31) stay per occurrence.

## Acceptance Criteria

- [ ] Hypothesis property tests of `group_key`: it is unchanged when `event_id`, timestamps, line numbers, the exception value or contexts vary; it changes when the fingerprint, the exception type, or the innermost in-app frame's module or function changes; and a `{{ default }}` fingerprint entry expands to the default key
- [ ] `sump claim` returns schema version 2 with one `groups` entry per key, holding every pending occurrence of up to the 100 oldest groups
- [ ] Regression tests: acknowledging a grouped claim retains all of its occurrences, and after expiry the next claim returns the same groups
- [ ] `--instructions` describes `groups` and no longer asks agents to deduplicate; `PROJECT.md` no longer lists grouping as a non-goal

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:35Z golden-khaki-heron todo → planning
- 2026-11-27T11:02:14Z golden-khaki-heron: replaced notes; changed difficulty, description, acceptance criteria
- 2026-11-27T11:02:14Z golden-khaki-heron planning → cold-read
