---
title: Notify when a new error is captured
status: planning
labels:
  - notifications
priority: medium
depends_on:
  - TASK-26
created: 2026-10-26
---

## Description

Captured errors are invisible until someone runs sump claim. Projects like circuitry now treat Sump as the place failures are reported (a refresh skips a broken scraper source and records it in Sump instead of stopping), so a person or agent needs to hear about new errors. Decide the channel (a configured hook command, a desktop notification, or both) and notify once per new error group, not per occurrence, so a recurring failure doesn't notify on every run. Depends on the grouping task (Group repeated occurrences of the same error in claims).

## Acceptance Criteria

- [ ] The notification channel and its configuration are decided and recorded in the task notes
- [ ] A new error group triggers exactly one notification; further occurrences of that group don't
- [ ] A notification failure is reported loudly and never loses the captured error
- [ ] README and --instructions describe how to configure notifications

## Notes

Backlog.md ID: TASK-29

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:41Z golden-khaki-heron todo → planning
