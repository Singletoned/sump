---
title: Push main to GitHub so the public repo shows current work
status: dropped
created: 2026-12-17
provisional: true
---

## Description

Context: Ed promotes this repository on his CV, so its GitHub page is what recruiters and hiring engineers see. It needs to look like a solid, maintained open-source project. Found in a review of github.com/singletoned on 2026-12-17. A standard public-project checklist is being written in chitty; follow it once it exists.

Local main was 110 commits ahead of origin/main on 2026-12-17; GitHub shows much older code than PyPI and the CV describe. Ed has asked for each project to push its own work. Push main (and release tags), then confirm `git rev-list --count origin/main..main` is 0.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

## Summary

Already done: on 2026-12-17 `origin/main` is one Chitty setup commit behind `main`, and tag `v0.1.0` is on GitHub. Keeping GitHub current is part of the end-of-sprint check, TASK-35.

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:21Z friendly-dusky-dormouse: changed summary
- 2026-12-17T18:46:21Z friendly-dusky-dormouse backlog → dropped
