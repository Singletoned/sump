---
title: 'GitHub About box: description, homepage, topics'
status: todo
labels:
  - epic:public-repo
priority: medium
created: 2026-12-17
moved_from: TASK-DD3Z6J
---

## Description

The repository `Singletoned/sump` is public and linked from Ed's CV, but its GitHub About box has no description, homepage or topics (checked with `gh repo view Singletoned/sump --json description,homepageUrl,repositoryTopics`). The one-line summary also differs between places: `pyproject.toml` says `Record Sentry SDK errors in a machine-local registry`, while the README opens with a longer sentence starting `Sump records Python Sentry SDK errors…`.

Write one summary sentence and use it, word for word, in three places:

- the `description` in `pyproject.toml` (shown on PyPI after the next release; publishing a release is out of scope);
- the first sentence of the README's opening paragraph, under the `# Sump` title; the rest of that paragraph stays;
- the GitHub About description.

The sentence must not start with the project name, so it reads well both alone and under the title, and is unaffected by `TASK-41` (lowercase project name). Keep it under 120 characters, with only one full stop, at the end. Suggested: `A Sentry SDK transport that records Python errors in a machine-local registry for coding agents to collect.` The worker may improve it.

Then set the About box with `gh repo edit Singletoned/sump`: the description, homepage `https://pypi.org/project/sump/`, and topics `python`, `sentry`, `sentry-sdk`, `error-reporting`, `ai-agents`, `developer-tools`. Approving this ticket authorises that edit to the public repository.

The About homepage is PyPI on purpose; `[project.urls]` in `pyproject.toml` keeps its GitHub links. The dev environment runs Python 3.10, which has no `tomllib`; read the `description` line with a regular expression rather than adding a dependency. No property test suits: this checks fixed text in two files.

Out of scope: README badges (`TASK-39`), the README demo (`TASK-37`), other README wording.

## Acceptance Criteria

- [ ] A unittest in `tests/test_metadata.py` (class `ProjectSummaryTests`) checks that the README's opening paragraph under the title starts with the `description` from `pyproject.toml`, that the description ends at its only full stop, is under 120 characters and does not start with `Sump` or `sump`. It fails on today's files.
- [ ] `gh repo view Singletoned/sump --json description,homepageUrl,repositoryTopics` shows the same sentence, the PyPI homepage and the six topics, in any order.
- [ ] `make check` passes.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

## History

- 2026-12-17T18:45:25Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:25Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:23Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:26Z friendly-dusky-dormouse: changed priority
- 2026-12-17T18:46:26Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:51Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-DD3Z6J
- 2026-12-17T18:55:07Z plan-loop: changed owner
- 2026-12-17T18:55:07Z plan-loop to-plan → planning
- 2026-12-17T18:55:40Z plan-loop: changed title, description, acceptance criteria
- 2026-12-17T18:55:43Z plan-loop planning → cold-read
- 2026-12-17T18:56:12Z plan-loop: changed description, acceptance criteria
- 2026-12-17T18:56:12Z plan-loop: changed acceptance criteria
- 2026-12-17T18:59:17Z plan-loop cold-read → to-approve
- 2026-12-17T19:02:42Z plan-loop: changed owner
- 2026-12-17T20:39:15Z human to-approve → todo
