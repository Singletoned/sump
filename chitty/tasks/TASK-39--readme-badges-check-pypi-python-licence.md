---
title: 'README badges: check, PyPI, Python, licence'
status: done
labels:
  - epic:public-repo
  - untestable
priority: medium
depends_on:
  - TASK-40
created: 2026-12-17
moved_from: TASK-MBKQWD
---

## Description

`README.md` has no badges, so a visitor on GitHub or PyPI cannot see at a glance whether the build passes, which version is out, which Python versions it supports or its licence.

Add one row of four shields.io badges directly under the `# Sump` heading in `README.md`:

- Check workflow status for `check.yml` on `main` in `Singletoned/sump`, linking to that workflow's runs page.
- PyPI version of `sump`, linking to https://pypi.org/project/sump/.
- Supported Python versions, from `requires-python` in `pyproject.toml` on `main` (shields.io `python/required-version-toml`). Do not use `pypi/pyversions`: the package has no per-version classifiers, so that badge shows only `3`.
- Licence (MIT), linking to `LICENSE`.

Use absolute URLs for badge links, because PyPI renders the same `README.md` as the project description and relative links break there.

Out of scope: pushing `main`. GitHub does not have `check.yml` yet, so the check badge shows "repo or workflow not found" until a person pushes; that is expected. Adding Python version classifiers to `pyproject.toml` is also out of scope.

## Plan

Add four linked shields.io badges below the existing README heading, using absolute links and the main-branch pyproject.toml for Python requirements. Verify the Markdown and run the configured checks.

## Notes

### 2026-12-17T21:46:20Z tidy-quartz-vole

Decided: heading capitalisation -> retain the existing lowercase heading, because project guidance names software in lowercase.

### 2026-12-17T21:47:52Z tidy-quartz-vole

The existing metadata test failed after adding badges because it expects the description immediately after the heading; update it to allow the badge row while retaining the description check.

### 2026-12-17T21:50:15Z quick-khaki-kestrel

Reviewed: README badge row meets the requested links and sources; the lowercase heading choice follows project guidance.
1: pass - README diff places four linked shields under the heading with absolute destinations; check targets main and check.yml, PyPI targets sump, Python reads main pyproject.toml, and MIT links to LICENSE.
2: pass - curl returned PyPI v0.1.0, Python >=3.10 and MIT; the check badge reported repo or workflow not found as expected before push.
3: pass - make check passed formatting, lint and all 89 tests, including the adjusted metadata test.

## Summary

Added four linked README badges and adjusted the metadata test to permit the badge row. Verified the Python badge returns >=3.10; the check badge may remain unavailable until main is pushed.

## History

- 2026-12-17T18:45:24Z friendly-dusky-dormouse → backlog
- 2026-12-17T18:45:24Z friendly-dusky-dormouse: changed notes
- 2026-12-17T18:46:21Z friendly-dusky-dormouse: changed labels
- 2026-12-17T18:46:25Z friendly-dusky-dormouse: changed priority, dependencies
- 2026-12-17T18:46:25Z friendly-dusky-dormouse backlog → to-plan
- 2026-12-17T18:46:49Z friendly-dusky-dormouse: changed description
- 2026-12-17T18:47:04Z friendly-dusky-dormouse: renumbered from TASK-MBKQWD
- 2026-12-17T20:52:28Z plan-loop: changed owner
- 2026-12-17T20:52:28Z plan-loop to-plan → planning
- 2026-12-17T20:53:04Z plan-loop: replaced notes; changed title, labels, description
- 2026-12-17T20:53:07Z plan-loop planning → cold-read
- 2026-12-17T20:53:30Z plan-loop cold-read → to-approve
- 2026-12-17T20:53:45Z plan-loop: changed owner
- 2026-12-17T21:44:35Z human to-approve → todo
- 2026-12-17T21:44:48Z tidy-quartz-vole todo → doing
- 2026-12-17T21:45:51Z tidy-quartz-vole: ran work with agent_command
- 2026-12-17T21:46:20Z tidy-quartz-vole: changed notes; wrote the plan
- 2026-12-17T21:46:43Z tidy-quartz-vole: changed summary
- 2026-12-17T21:47:52Z tidy-quartz-vole: changed notes
- 2026-12-17T21:48:00Z tidy-quartz-vole: changed summary
- 2026-12-17T21:48:18Z tidy-quartz-vole: changed owner
- 2026-12-17T21:48:18Z tidy-quartz-vole doing → review
- 2026-12-17T21:49:33Z quick-khaki-kestrel: ran review with agent_command
- 2026-12-17T21:50:15Z quick-khaki-kestrel: changed notes
- 2026-12-17T21:50:15Z quick-khaki-kestrel review → done
