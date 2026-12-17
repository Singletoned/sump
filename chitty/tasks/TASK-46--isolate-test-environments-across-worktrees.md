---
title: Isolate test environments across worktrees
status: done
created: 2026-12-17
moved_from: TASK-JSZNFM
---

## Description

During TASK-44 review, running `make check` while a detached base worktree was created led `tests.test_server.ServerTests.test_event_and_non_event` to fail with `KeyError: 'message'`; its subprocess loaded the base checkout from the shared `/Users/singletoned/.envs/sump` environment. The same test passed after the environment was resynced to the ticket checkout. Isolate worktree environments so concurrent checks cannot silently run code from another checkout.

## Plan

Force all Makefile uv commands to use each checkout’s local .venv, including inherited virtual environment settings; document the development workflow and add a regression test exercising setup and check in separate checkout paths under a conflicting inherited environment. Verify the test fails before the fix, then run formatting and checks.

## Notes

### 2026-12-17T21:12:07Z intrepid-ginger-yellowhammer

Regression test python3 -m unittest tests.test_worktree_environment fails before the fix: make setup and check pass the inherited shared UV_PROJECT_ENVIRONMENT and VIRTUAL_ENV to uv instead of the checkout-local .venv.

### 2026-12-17T21:12:37Z intrepid-ginger-yellowhammer

GNU Make 3.81 on this machine does not accept combined override export assignments: make check exposed that the inherited shared environment remained in use. Use separate override assignments and export directives.

### 2026-12-17T21:15:27Z kind-quartz-dormouse

Reviewed: No explicit acceptance criteria. The Makefile overrides inherited environment paths per checkout, and the README documents direct uv usage. `make check` passed 87 tests, `make compatibility` passed both SDK suites, and `mate --list` succeeded. The new environment test failed against the main-branch Makefile with shared paths instead of checkout-local `.venv` paths and passed in `make check`.

## Summary

Make targets override inherited virtual environment settings with the checkout-local .venv; documented direct uv usage and added a regression test for separate checkout paths. Verified setup, format, check, compatibility, test, build, smoke and mate --list. The regression test failed against the original Makefile.

## History

- 2026-12-17T21:09:58Z jolly-navy-toad → todo
- 2026-12-17T21:10:25Z jolly-navy-toad: renumbered from TASK-JSZNFM
- 2026-12-17T21:11:26Z intrepid-ginger-yellowhammer todo → doing
- 2026-12-17T21:11:36Z intrepid-ginger-yellowhammer: ran work with agent_command
- 2026-12-17T21:11:57Z intrepid-ginger-yellowhammer: wrote the plan
- 2026-12-17T21:12:07Z intrepid-ginger-yellowhammer: changed notes
- 2026-12-17T21:12:37Z intrepid-ginger-yellowhammer: changed notes
- 2026-12-17T21:13:29Z intrepid-ginger-yellowhammer: changed summary
- 2026-12-17T21:13:38Z intrepid-ginger-yellowhammer: changed owner
- 2026-12-17T21:13:38Z intrepid-ginger-yellowhammer doing → review
- 2026-12-17T21:14:52Z kind-quartz-dormouse: ran review with agent_command
- 2026-12-17T21:15:27Z kind-quartz-dormouse: changed notes
- 2026-12-17T21:15:27Z kind-quartz-dormouse review → done
