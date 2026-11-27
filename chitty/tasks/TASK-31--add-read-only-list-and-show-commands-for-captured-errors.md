---
title: Add read-only list and show commands for captured errors
status: planning
created: 2026-11-27
---

## Description

On 2026-11-26 the user reported "`make release` failed" with no output. The agent first tried `sump list chitty` and got `invalid choice: 'list' (choose from claim, acknowledge, capture)`. `claim` takes ownership of errors, which suits a worker that will fix them, but not an agent that only needs to see what went wrong. The agent reran the checks instead (about 5 minutes) and the user ended up pasting the output.

Proposal: `sump list <project>` (recent errors, newest first, one line each: id, time, message) and `sump show <id>` (the full event with its context). Neither claims nor acknowledges.

## Notes

Suggestion origin: chitty

## History

- 2026-11-27T10:59:26Z golden-khaki-heron → backlog
- 2026-11-27T10:59:27Z golden-khaki-heron: changed notes
- 2026-11-27T10:59:45Z golden-khaki-heron backlog → planning
