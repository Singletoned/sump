---
title: 'README demo: show a real capture-and-claim run first'
status: done
labels:
  - epic:public-repo
  - untestable
priority: low
created: 2026-12-17
moved_from: TASK-GJD3MB
---

## Description

The repository is public and promoted on Ed's CV, so visitors judge it from the top of `README.md`. Today the opening sentence is followed by compatibility notes, then developer commands (`make setup`, `make smoke`) and a section on Chitty tickets. A visitor has to read about 40 lines before seeing how to use sump, and never sees it working.

Make the top of `README.md` show sump working, in this order:

1. The title and opening paragraph, as now.
2. `## Demo`: a console transcript of a real run, as a fenced `console` block of about 15 lines. It shows a Python script calling `sump.init(project=...)` and raising an exception, then `sump list` showing the captured error, then `sump claim` and `sump acknowledge`. Run the commands with `SUMP_STATE_DIR="$PWD/tmp/demo"` (it must be absolute; add `tmp/` to `.gitignore`, which does not ignore it yet) and paste their real output. Long JSON lines and the traceback may be cut with `…`, keeping the `claim_id` that `sump acknowledge` uses.
3. `## Install`: the existing "Compatibility and installation" content (the `uv add sump` / `pip install sump` block and the compatibility line), renamed.
4. `## Quick start`: the existing "Application setup" content, renamed.

Move all developer content into one `## Development` section just before "Releasing", keeping its text: "For Sump development itself" with the `make` commands, the mate note, the `make smoke` paragraph, and the "Repository tickets" section. Leave the other sections as they are and in their current order.

Use a text transcript, not a GIF or asciinema recording: text is searchable and copyable, needs no binary file or recording tool, and is easy to refresh when output changes.

Other tickets in `epic:public-repo` touch the same file. Whichever lands second adapts on rebase:

- TASK-39 adds a badge row under the title; it goes above the demo.
- TASK-41 lowercases "Sump"; the demo follows whichever spelling is on `main`.
- TASK-44 changes `sump claim` output; if it lands first, the transcript shows its output.

Out of scope: rewriting other README sections, badges, the GitHub About box, and any tool or test that regenerates the transcript.

## Acceptance Criteria

- [ ] `grep -n '^## ' README.md` lists `Demo`, `Install` and `Quick start` first, in that order, and `Development` straight before `Releasing`; no `make` command or "Repository tickets" text remains above `Development`.
- [ ] The demo block shows `sump.init`, a raised exception, and `sump list`, `sump claim` and `sump acknowledge` with real output.

## Plan

Record an isolated real capture, list, claim and acknowledgement; reorganize the README and ignore demo state; verify headings and project checks.

## Notes

### 2026-12-17T21:26:06Z tidy-indigo-crane

Reviewed: README demo and development section verified; `make check` passed (89 tests).
1: pass - `grep -n '^## ' README.md` confirms heading order; diff confirms development content moved intact below all other sections.
2: pass - Ran the documented capture, list, claim and acknowledgement in an isolated temporary directory; list showed the RuntimeError, claim returned one group and an ID, and acknowledgement returned true for that ID.

## Summary

Added a real isolated capture-and-claim transcript, reorganized README sections, and ignored demo state. Verified the recorded commands, heading order, and make check.

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:23Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:26Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:26Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-GJD3MB
- 2026-12-17T19:24:39Z plan-loop: changed owner
- 2026-12-17T19:24:39Z plan-loop to-plan → planning
- 2026-12-17T19:25:23Z plan-loop: changed title, description, acceptance criteria
- 2026-12-17T19:25:24Z plan-loop planning → cold-read
- 2026-12-17T19:25:25Z plan-loop: changed labels
- 2026-12-17T19:26:12Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:27:22Z plan-loop: replaced notes
- 2026-12-17T19:27:22Z plan-loop cold-read → to-approve
- 2026-12-17T19:27:37Z plan-loop: changed description, acceptance criteria
- 2026-12-17T19:27:59Z plan-loop: changed owner
- 2026-12-17T20:40:22Z human to-approve → todo
- 2026-12-17T21:22:05Z nimble-amber-lapwing todo → doing
- 2026-12-17T21:22:23Z nimble-amber-lapwing: ran work with agent_command
- 2026-12-17T21:22:35Z nimble-amber-lapwing: wrote the plan
- 2026-12-17T21:23:28Z nimble-amber-lapwing: changed summary
- 2026-12-17T21:24:06Z nimble-amber-lapwing: changed owner
- 2026-12-17T21:24:06Z nimble-amber-lapwing doing → review
- 2026-12-17T21:25:26Z tidy-indigo-crane: ran review with agent_command
- 2026-12-17T21:26:06Z tidy-indigo-crane: changed notes
- 2026-12-17T21:26:06Z tidy-indigo-crane review → done
