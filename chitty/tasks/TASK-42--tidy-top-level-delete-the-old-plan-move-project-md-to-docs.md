---
title: 'Tidy top level: delete the old plan, move PROJECT.md to docs/'
status: todo
labels:
  - epic:public-repo
priority: medium
created: 2026-12-17
moved_from: TASK-Q2T82R
---

## Description

The repository is public, so its top level should hold only what a visitor expects. Two planning documents are still there:

- `IMPLEMENTATION_PLAN.md` is the finished original plan. It is now wrong (it says sump stores every occurrence without grouping it), and Chitty tickets hold the work now. Delete it; Git history keeps it.
- `PROJECT.md` is the living statement of goals and boundaries. Move it to `docs/project.md` with `git mv`, so history follows it, and keep its content as it is.

Nothing outside `chitty/` links to either file today (the only mention is inside `IMPLEMENTATION_PLAN.md` itself), so no other file needs updating.

TASK-41 (lowercase project name, not yet built) also edits both files. Whichever ticket lands second adapts on rebase: edits to `PROJECT.md` follow the rename, and edits to `IMPLEMENTATION_PLAN.md` are dropped.

No property test: this is a file move and a deletion, checked by one search.

Out of scope: rewriting or updating `PROJECT.md`'s content, adding a link to it from `README.md`, and the `IMPLEMENTATION_PLAN.md` references in backlog tickets TASK-1 and TASK-2.

## Acceptance Criteria

- [ ] `git ls-files IMPLEMENTATION_PLAN.md PROJECT.md docs/` prints only `docs/project.md`, and `git log --follow --oneline docs/project.md` includes commit `4d3ee76` ("Document Sump project vision").
- [ ] `git grep -n -E 'PROJECT\.md|IMPLEMENTATION_PLAN' -- ':!chitty'` prints nothing, and `make check` passes.

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:22Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:25Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:25Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:50Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-Q2T82R
- 2026-12-17T19:05:56Z plan-loop: changed owner
- 2026-12-17T19:05:56Z plan-loop to-plan → planning
- 2026-12-17T19:06:37Z plan-loop: replaced notes; changed title, description
- 2026-12-17T19:06:37Z plan-loop: changed acceptance criteria
- 2026-12-17T19:06:37Z plan-loop: changed acceptance criteria
- 2026-12-17T19:06:42Z plan-loop: changed description
- 2026-12-17T19:06:42Z plan-loop planning → cold-read
- 2026-12-17T19:07:27Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:07:27Z plan-loop cold-read → to-approve
- 2026-12-17T19:07:47Z plan-loop: changed owner
- 2026-12-17T20:39:34Z human to-approve → todo
