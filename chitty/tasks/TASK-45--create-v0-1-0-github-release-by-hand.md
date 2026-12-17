---
title: Create v0.1.0 GitHub Release by hand
status: todo
labels:
  - epic:public-repo
  - owner:human
priority: low
depends_on:
  - TASK-38
created: 2026-12-17
moved_from: TASK-NZPST4
---

## Description

Tag `v0.1.0` predates the release workflow job from TASK-38, so it has no GitHub Release. After TASK-38 lands on `main` and `main` is pushed, create that Release once by hand from the `0.1.0` section of `CHANGELOG.md`: run `mkdir -p tmp && python3 scripts/changelog_section.py 0.1.0 > tmp/notes.md`, then `gh release create v0.1.0 --verify-tag --title v0.1.0 --notes-file tmp/notes.md`.

This publishes to the public GitHub repository, so a person runs it; an agent cannot. Later tags get their Release from the workflow.

Out of scope: changing the `v0.1.0` tag or re-publishing to PyPI.

## Acceptance Criteria

- [ ] `gh release view v0.1.0` shows the Release with the `0.1.0` changelog section as its notes.

## History

- 2026-12-17T19:30:11Z plan-loop → planning
- 2026-12-17T19:31:28Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:32:24Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:32:24Z plan-loop planning → to-approve
- 2026-12-17T19:32:35Z plan-loop: renumbered from TASK-NZPST4
- 2026-12-17T20:40:26Z human to-approve → todo
