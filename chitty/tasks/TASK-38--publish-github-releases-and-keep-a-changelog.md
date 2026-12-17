---
title: Publish GitHub Releases and keep a CHANGELOG
status: planning
labels:
  - epic:public-repo
  - owner:plan-loop
priority: low
created: 2026-12-17
moved_from: TASK-H2HZZV
---

## Description

The repository is promoted on Ed's CV. There are no GitHub Releases and no changelog. Have `.github/workflows/release.yml` create a GitHub Release with notes for each version tag.

Commit messages are mostly Chitty bookkeeping (`chitty: edit TASK-...`), so notes generated from commits would be noise.

## Questions

- [x] Where should release notes come from? A) a hand-kept `CHANGELOG.md`, with the release step copying the new version's section into the GitHub Release (recommended: simple and readable, one more step at release time); B) generate them from the summaries of Chitty tickets done since the last tag; C) GitHub's generated notes from commits (noisy here).

  A: a hand-kept `CHANGELOG.md`; the release step copies the new version section into the GitHub Release.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:23Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:26Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:26Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:50Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:46:50Z friendly-dusky-dormouse: changed questions
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-H2HZZV
- 2026-12-17T18:52:07Z friendly-dusky-dormouse: changed questions
- 2026-12-17T19:29:01Z plan-loop: changed owner
- 2026-12-17T19:29:01Z plan-loop to-plan → planning
