---
title: 'GitHub About box: description, homepage, topics'
status: done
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

## Plan

Add a unittest for the shared summary and demonstrate its failure; update the README and package metadata, set the authorized GitHub About fields, and run the project checks.

## Notes

### 2026-12-17T18:45:25Z friendly-dusky-dormouse

Suggestion origin: /Users/singletoned/src/singletoned/cv

### 2026-12-17T20:52:31Z youthful-silver-toad

Decided: summary wording -> use the suggested sentence, because it accurately describes the transport and meets the length and punctuation requirements.

### 2026-12-17T20:52:43Z youthful-silver-toad

Before the metadata update, uv run python -m unittest tests.test_metadata failed because the README did not start with the project description.

### 2026-12-17T20:55:13Z eager-dusky-eel

Reviewed: Summary and public repository metadata match the requirements.
1: pass - `python3 -m unittest tests.test_metadata` with the new test on the merge base failed with `AssertionError: False is not true`; the test passes in `make check` on this branch.
2: pass - `gh repo view Singletoned/sump --json description,homepageUrl,repositoryTopics` returned the shared sentence, PyPI homepage and all six requested topics.
3: pass - `make check` passed formatting, lint and 84 tests.

## Summary

Unified the README, package metadata and GitHub About description; set the PyPI homepage and six requested topics. The new metadata unittest failed before the change and make check passes.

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
- 2026-12-17T20:52:07Z youthful-silver-toad todo → doing
- 2026-12-17T20:52:18Z youthful-silver-toad: ran work with agent_command
- 2026-12-17T20:52:30Z youthful-silver-toad: wrote the plan
- 2026-12-17T20:52:31Z youthful-silver-toad: changed notes
- 2026-12-17T20:52:43Z youthful-silver-toad: changed notes
- 2026-12-17T20:53:11Z youthful-silver-toad: changed summary
- 2026-12-17T20:53:24Z youthful-silver-toad: changed owner
- 2026-12-17T20:53:24Z youthful-silver-toad doing → review
- 2026-12-17T20:54:39Z eager-dusky-eel: ran review with agent_command
- 2026-12-17T20:55:13Z eager-dusky-eel: changed notes
- 2026-12-17T20:55:13Z eager-dusky-eel review → done
