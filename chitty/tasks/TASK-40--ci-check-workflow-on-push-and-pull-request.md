---
title: CI check workflow on push and pull request
status: done
labels:
  - epic:public-repo
priority: high
created: 2026-12-17
moved_from: TASK-NGKVM3
---

## Description

The repository is promoted on Ed's CV, so its GitHub page needs to look maintained. The only workflow, `.github/workflows/release.yml`, runs on version tags, so nothing checks pushes to `main` or pull requests, and there is no status for a README badge to show.

Add `.github/workflows/check.yml`. TASK-39 builds its README badge from this file name, so keep it.

- Triggers: push to `main` and `pull_request`.
- One job on `ubuntu-24.04` that runs `make check` and `make compatibility` on Python 3.10, the minimum supported version and the one `release.yml` and `.python-version` use.
- Follow the style of `release.yml`: top-level `permissions: {}`, job permission `contents: read` only, a `timeout-minutes`, `actions/checkout` with `persist-credentials: false`, actions pinned to the same commit SHAs with version comments, and the same "Install uv" and "Install Python" steps.
- In `README.md`, add one sentence beside the `make` commands saying the check workflow runs `make check` and `make compatibility` on every push to `main` and every pull request.

No property test suits: this is a fixed configuration file with no code. Out of scope: a Python version matrix, the build and smoke steps (the release workflow keeps those), changing `release.yml`, adding `actionlint` to `make check`, and the badge itself (TASK-39). Seeing a real run go green needs a push, which the person does; TASK-35 covers checking that CI is green.

## Acceptance Criteria

- [x] `actionlint .github/workflows/check.yml` exits 0, and the file has the triggers, permissions, pinned actions and the two `make` steps described above.
- [x] `README.md` names the check workflow and links to `.github/workflows/check.yml`.
- [x] Regression: `make check` and `make compatibility` pass locally.

## Plan

Mirror the release workflow setup and security settings in a push and pull request check workflow, document it beside the development commands, then run actionlint and both make targets.

## Notes

### 2026-12-17T20:44:10Z vivid-maroon-gannet

Reviewed: Workflow and documentation meet the requirements.
1: pass - `actionlint .github/workflows/check.yml` exits 0; inspected workflow against release setup, triggers, permissions, action pins, Python version and make steps.
2: pass - inspected `README.md`; the linked check workflow sentence names both commands and triggers.
3: pass - `make check && make compatibility` exits 0; 80 check tests and both 11-test compatibility runs pass.

## Summary

Added the check workflow and documented its triggers and commands. actionlint, make check, and make compatibility pass locally; a GitHub run requires a push.

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:24Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:21Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:24Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:24Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:49Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-NGKVM3
- 2026-12-17T18:52:21Z plan-loop: changed owner
- 2026-12-17T18:52:21Z plan-loop to-plan → planning
- 2026-12-17T18:53:01Z plan-loop: replaced notes; changed title, description, acceptance criteria
- 2026-12-17T18:53:05Z plan-loop: changed description
- 2026-12-17T18:53:05Z plan-loop planning → cold-read
- 2026-12-17T18:53:45Z plan-loop: changed description
- 2026-12-17T18:53:45Z plan-loop cold-read → to-approve
- 2026-12-17T18:54:05Z plan-loop: changed owner
- 2026-12-17T20:38:26Z human to-approve → todo
- 2026-12-17T20:40:35Z tidy-indigo-wren todo → doing
- 2026-12-17T20:40:49Z tidy-indigo-wren: ran work with agent_command
- 2026-12-17T20:41:00Z tidy-indigo-wren: wrote the plan
- 2026-12-17T20:41:28Z tidy-indigo-wren: changed summary
- 2026-12-17T20:41:36Z tidy-indigo-wren: changed owner
- 2026-12-17T20:41:36Z tidy-indigo-wren doing → review
- 2026-12-17T20:43:12Z vivid-maroon-gannet: ran review with agent_command
- 2026-12-17T20:44:10Z vivid-maroon-gannet: changed notes; ticked acceptance criteria
- 2026-12-17T20:44:10Z vivid-maroon-gannet review → done
