---
title: Group repeated occurrences of the same error in claims
status: planning
labels:
  - claims
priority: medium
created: 2026-10-26
---

## Description

Every captured occurrence is a separate entry in a claim, so an error that recurs on every run (for example a scraped site that stays broken for a week of daily runs in circuitry) arrives as many claims for one problem, and the instructions tell agents to deduplicate by hand. Give each occurrence a group key: the event's Sentry fingerprint when the caller set one (scope.fingerprint, so callers like circuitry can group by source), otherwise the exception type plus the innermost in-app frame. Claims return one entry per group, with its occurrence count, first and last capture times and a representative event; acknowledging a claim acknowledges every occurrence in it.

## Acceptance Criteria

- [ ] Occurrences with the same caller-set fingerprint, or the same exception type and innermost in-app frame, share one group key
- [ ] sump claim returns one entry per group with count, first and last capture times and a representative event, in a new claim schema version
- [ ] Acknowledging a claim acknowledges every grouped occurrence; redelivery after expiry keeps groups intact
- [ ] --instructions no longer tells agents to deduplicate occurrences themselves

## Notes

Backlog.md ID: TASK-26

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:35Z golden-khaki-heron todo → planning
