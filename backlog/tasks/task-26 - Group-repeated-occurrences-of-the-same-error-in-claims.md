---
id: TASK-26
title: Group repeated occurrences of the same error in claims
status: To Do
assignee: []
created_date: '2026-10-26T21:42:00Z'
labels:
  - claims
dependencies: []
priority: medium
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Every captured occurrence is a separate entry in a claim, so an error that recurs on every run (for example a scraped site that stays broken for a week of daily runs in circuitry) arrives as many claims for one problem, and the instructions tell agents to deduplicate by hand. Give each occurrence a group key: the event's Sentry fingerprint when the caller set one (scope.fingerprint, so callers like circuitry can group by source), otherwise the exception type plus the innermost in-app frame. Claims return one entry per group, with its occurrence count, first and last capture times and a representative event; acknowledging a claim acknowledges every occurrence in it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Occurrences with the same caller-set fingerprint, or the same exception type and innermost in-app frame, share one group key
- [ ] #2 sump claim returns one entry per group with count, first and last capture times and a representative event, in a new claim schema version
- [ ] #3 Acknowledging a claim acknowledges every grouped occurrence; redelivery after expiry keeps groups intact
- [ ] #4 --instructions no longer tells agents to deduplicate occurrences themselves
<!-- AC:END -->
