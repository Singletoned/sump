---
title: Give `sump.init` its own context manager
status: done
labels:
  - sdk
priority: high
difficulty: low
created: 2026-10-26
---

## Description

`sump.init` (`src/sump/_sdk.py`) returns `sentry_sdk.init`'s `_InitGuard`. Its `__enter__` and `__exit__` emit a `DeprecationWarning` in sentry-sdk 2.x, and the guard goes away in 3.0. Callers such as circuitry use `with sump.init(...)` so that the client is closed when a short-lived process ends.

Return a small Sump-owned context manager instead. Entering it returns the context manager itself; leaving it calls `close()` on the client that `sentry_sdk.get_client()` returns immediately after `sentry_sdk.init`. In 2.0.0, `is_active()` stays true after `close()`, so tests check that later captures are not stored. Change the return annotation to match. Commit `017849d` removed the guard from Sump's own tests only; the public function still returns it.

Scope: `init` in `src/sump/_sdk.py` and `tests/test_sdk.py` (rewrite the test that patches `sentry_sdk.init` to return a sentinel). `make compatibility` also runs `tests/test_sdk.py` `make compatibility` also runs against sentry-sdk 2.0.0, which emits no deprecation warning, so the warning check only has teeth on the locked version. Plain `sump.init(...)` without `with` is already covered by `test_initializes_real_sdk_with_project_transport_without_network`.
Out of scope: `capture_message`, which does not use the return value.

No property test: one function with fixed behaviour and no varying input.

## Acceptance Criteria

- [x] Under `warnings.simplefilter("error")`, `with sump.init("example-app", default_integrations=False):` raises no warning with the locked sentry-sdk, and an event captured after the block is not stored

## Plan

Add a regression test for warning-free context use and post-close capture, then return a Sump-owned context manager bound to the initialized client. Update the option-forwarding test and run project checks and compatibility.

## Notes

Regression test failed before the fix: the locked Sentry SDK raises DeprecationWarning on context entry.

Reviewed:
1: pass - `make check` and `make compatibility` pass. Applying the new test to the merge base and running `uv run python -W error::DeprecationWarning -m unittest tests.test_sdk.InitializationTests.test_context_closes_client_without_warnings` fails with the Sentry context guard DeprecationWarning.

## Summary

Sump now returns its own context manager, closing the initialized client on exit. Regression test confirms warning-free use and no stored events after exit; make check and make compatibility pass.

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:37Z golden-khaki-heron todo → planning
- 2026-11-27T11:01:22Z golden-khaki-heron: replaced notes; changed title, difficulty, description, acceptance criteria
- 2026-11-27T11:01:22Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:04:57Z golden-khaki-heron: changed description, acceptance criteria
- 2026-11-27T11:04:57Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:36:26Z golden-khaki-adder todo → doing
- 2026-11-27T11:36:51Z golden-khaki-adder: wrote the plan
- 2026-11-27T11:37:08Z golden-khaki-adder: changed notes
- 2026-11-27T11:38:05Z golden-khaki-adder: changed summary
- 2026-11-27T11:38:21Z golden-khaki-adder doing → review
- 2026-11-27T11:40:47Z vivid-ginger-falcon: changed notes; ticked acceptance criteria
- 2026-11-27T11:40:47Z vivid-ginger-falcon review → done
