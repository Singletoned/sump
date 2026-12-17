---
title: Isolate test environments across worktrees
status: todo
created: 2026-12-17
moved_from: TASK-JSZNFM
---

## Description

During TASK-44 review, running `make check` while a detached base worktree was created led `tests.test_server.ServerTests.test_event_and_non_event` to fail with `KeyError: 'message'`; its subprocess loaded the base checkout from the shared `/Users/singletoned/.envs/sump` environment. The same test passed after the environment was resynced to the ticket checkout. Isolate worktree environments so concurrent checks cannot silently run code from another checkout.

## History

- 2026-12-17T21:09:58Z jolly-navy-toad → todo
- 2026-12-17T21:10:25Z jolly-navy-toad: renumbered from TASK-JSZNFM
