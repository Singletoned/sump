---
title: Add a compact summary mode to sump claim
status: planning
labels:
  - claims
  - owner:plan-loop
priority: medium
created: 2026-12-17
moved_from: TASK-ZQSGN8
---

## Description

On 2026-12-10, `sump claim circuitry` returned 863 KB of JSON for 2 error groups, almost all of it HTTP breadcrumbs from a scrape run. Each group in a claim (`_claim_response` in `src/sump/_claims.py`) carries the newest occurrence's full record, including the whole Sentry event. The agent had to write a Python script to read the output.

An agent triaging errors needs only: group key, count, first and last captured times, tags, log message, exception type and value, and the last few stack frames. `sump show` (TASK-31) already gives the full record of one occurrence.

Related: TASK-43 also changes what a group shows. Plan them together. `src/sump/_instructions.py` has a 65-line cap.

## Questions

- [x] Should `sump claim` print the compact summary by default, with `sump show <occurrence_id>` for the full event (recommended: agents are the main users and no flag is added), or keep today's output and add a `--summary` flag?

  Compact summary by default, with `sump show <occurrence_id>` for the full event; no flag.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: circuitry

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
