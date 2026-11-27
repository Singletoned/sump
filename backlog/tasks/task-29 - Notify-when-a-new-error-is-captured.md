---
id: TASK-29
title: Notify when a new error is captured
status: To Do
assignee: []
created_date: '2026-10-26T21:42:00Z'
updated_date: '2026-10-26T21:42:00Z'
labels:
  - notifications
dependencies:
  - TASK-26
priority: medium
ordinal: 29000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Captured errors are invisible until someone runs sump claim. Projects like circuitry now treat Sump as the place failures are reported (a refresh skips a broken scraper source and records it in Sump instead of stopping), so a person or agent needs to hear about new errors. Decide the channel (a configured hook command, a desktop notification, or both) and notify once per new error group, not per occurrence, so a recurring failure doesn't notify on every run. Depends on the grouping task (Group repeated occurrences of the same error in claims).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The notification channel and its configuration are decided and recorded in the task notes
- [ ] #2 A new error group triggers exactly one notification; further occurrences of that group don't
- [ ] #3 A notification failure is reported loudly and never loses the captured error
- [ ] #4 README and --instructions describe how to configure notifications
<!-- AC:END -->
