---
title: Give `sump.init` its own context manager
status: cold-read
labels:
  - sdk
priority: high
difficulty: low
created: 2026-10-26
---

## Description

`sump.init` (`src/sump/_sdk.py`) returns `sentry_sdk.init`'s `_InitGuard`. Its `__enter__` and `__exit__` emit a `DeprecationWarning` in sentry-sdk 2.x, and the guard goes away in 3.0. Callers such as circuitry use `with sump.init(...)` so that the client is closed when a short-lived process ends.

Return a small Sump-owned context manager instead. Entering it returns the context manager itself; leaving it closes the client that `sump.init` created (`client.close()`). Change the return annotation to match. Commit `017849d` removed the guard from Sump's own tests only; the public function still returns it.

Scope: `init` in `src/sump/_sdk.py` and `tests/test_sdk.py`, which `make compatibility` also runs against sentry-sdk 2.0.0.
Out of scope: `capture_message`, which does not use the return value.

No property test: one function with fixed behaviour and no varying input.

## Acceptance Criteria

- [ ] Under `warnings.simplefilter("error")`, `with sump.init("example-app", default_integrations=False):` raises no warning, and after the block `sentry_sdk.get_client().is_active()` is false
- [ ] Regression tests: plain `sump.init(...)` without `with` leaves an active client whose captured events are stored

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:37Z golden-khaki-heron todo → planning
- 2026-11-27T11:01:22Z golden-khaki-heron: replaced notes; changed title, difficulty, description, acceptance criteria
- 2026-11-27T11:01:22Z golden-khaki-heron planning → cold-read
