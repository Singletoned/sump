---
title: Add a CI check workflow on push and pull request
status: to-plan
labels:
  - epic:public-repo
priority: high
created: 2026-12-17
moved_from: TASK-NGKVM3
---

## Description

The repository is promoted on Ed's CV, so its GitHub page needs to look maintained. Only `.github/workflows/release.yml` exists, and it runs only on version tags, so nothing checks pushes or pull requests.

Add a check workflow that runs on push to `main` and on pull requests, running `make check` and `make compatibility`. Follow the pinned-action, least-permission style of `release.yml`. The README badge is TASK-39.

## Notes

### 2026-12-17T18:45:24Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:24Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:21Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:24Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:24Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:49Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-NGKVM3
