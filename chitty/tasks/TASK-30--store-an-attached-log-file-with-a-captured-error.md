---
title: Store an attached log file with a captured error
status: planning
created: 2026-11-27
---

## Description

Chitty's `make release` now captures failures with `sump capture chitty --message ... --context-json '{"log": "<path>", "tail": [last 60 lines]}'` (Chitty commit f0e2345f7). The tail is a guess at what fits in the context; the full log lives in the repo's `tmp/release/`, which can be cleaned up and is local to one checkout.

Proposal: `sump capture <project> --message ... --attach <file>`, storing a copy of the file with the event and returning it from `claim` and from a read-only `show` (see the list/show suggestion). That lets an agent read the whole failure without rerunning it.

## Notes

Suggestion origin: chitty

## History

- 2026-11-27T10:59:25Z golden-khaki-heron → backlog
- 2026-11-27T10:59:26Z golden-khaki-heron: changed notes
- 2026-11-27T10:59:43Z golden-khaki-heron backlog → planning
