---
title: Use the lowercase project name everywhere
status: done
labels:
  - epic:public-repo
priority: medium
created: 2026-12-17
moved_from: TASK-P23ZVT
---

## Description

Ed names software in lowercase unless there is a good reason not to. The project is written "Sump" on 51 lines in the repository, including the `README.md` and `PROJECT.md` titles and the text `sump --instructions` prints for agents.

Write every "Sump" as plain lowercase "sump" (not in code backticks), outside `chitty/`, in these files: `README.md`, `PROJECT.md`, `IMPLEMENTATION_PLAN.md`, docstrings and instruction text in `src/sump/`, `scripts/smoke_installed.py` and `tests/test_cli.py`. Lowercase it at the start of sentences and headings too ("sump records…", "# sump", "## Report sump issues"). Keep "Sentry" and other product names as they are.

No property test: this is a fixed set of text edits, checked by one search.

Out of scope: Chitty tickets and Git history, and adding a lint rule that stops "Sump" coming back.

## Acceptance Criteria

- [x] `git grep -n -w Sump -- ':!chitty'` prints nothing.
- [x] `make check` passes.

## Plan

Replace the project name in the specified tracked text files, verify the repository-wide search is empty, and run the project checks.

## Notes

### 2026-12-17T20:59:14Z jolly-zinc-raven

Reviewed: The complete diff contains the requested lowercase text changes.
1: pass - `git grep -n -w Sump -- ':!chitty'` printed nothing (exit 1).
2: pass - `make check` passed formatting, lint and all 84 tests.

## Summary

Lowercased the project name in documentation, instructions, docstrings and smoke test text. The requested search is empty and make check passes.

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:24Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:22Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:25Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:25Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:49Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:46:55Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-P23ZVT
- 2026-12-17T19:03:43Z plan-loop: changed owner
- 2026-12-17T19:03:43Z plan-loop to-plan → planning
- 2026-12-17T19:04:07Z plan-loop: replaced notes; changed description, acceptance criteria
- 2026-12-17T19:04:10Z plan-loop planning → cold-read
- 2026-12-17T19:04:13Z plan-loop: changed description
- 2026-12-17T19:04:39Z plan-loop: changed description
- 2026-12-17T19:04:39Z plan-loop cold-read → to-approve
- 2026-12-17T19:04:55Z plan-loop: changed owner
- 2026-12-17T20:39:22Z human to-approve → todo
- 2026-12-17T20:56:27Z mellow-dusky-yellowhammer todo → doing
- 2026-12-17T20:56:43Z mellow-dusky-yellowhammer: ran work with agent_command
- 2026-12-17T20:56:53Z mellow-dusky-yellowhammer: wrote the plan
- 2026-12-17T20:57:26Z mellow-dusky-yellowhammer: changed owner, summary
- 2026-12-17T20:57:26Z mellow-dusky-yellowhammer doing → review
- 2026-12-17T20:58:46Z jolly-zinc-raven: ran review with agent_command
- 2026-12-17T20:59:14Z jolly-zinc-raven: changed notes; ticked acceptance criteria
- 2026-12-17T20:59:14Z jolly-zinc-raven review → done
