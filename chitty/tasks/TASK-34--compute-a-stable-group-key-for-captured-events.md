---
title: Compute a stable group key for captured events
status: done
labels:
  - claims
priority: medium
difficulty: low
created: 2026-11-27
moved_from: TASK-NVH3DX
---

## Description

Grouping claims (TASK-26) and notifications (TASK-29) both need a key that identifies "the same error". Add a pure function `group_key(event) -> str` in a new `src/sump/_grouping.py` (stub it first), and add `hypothesis` to the `dev` dependency group.

The key is the SHA-256 hex digest of `json.dumps(parts)`, which makes it safe to use as a filename. `parts` is:
- `event["fingerprint"]`, when it is a non-empty list, with each `"{{ default }}"` entry replaced by the default string. Callers set it with `scope.fingerprint`.
- Otherwise, `[default]`.

The default string is built as follows:
- For an exception, take the last entry in `event["exception"]["values"]` (sentry-sdk orders them oldest first). The string is its `type` plus the `module` (or, failing that, `filename`) and `function` of the last frame in its `stacktrace.frames` with a truthy `in_app`, falling back to the last frame. When the entry has no stacktrace, the string is the type alone. Line numbers are left out, so edits do not split groups.
- For a message, use `event["logentry"]["message"]` (the unformatted template, so parameters do not split groups), falling back to `event["message"]`.
- An event with neither raises `ValueError`.

Out of scope: using the key, which TASK-26 and TASK-29 do.

## Acceptance Criteria

- [x] Hypothesis property tests: `group_key` is unchanged when `event_id`, timestamps, line numbers, the exception value or contexts vary, and changes when the exception type or the last in-app frame's module or function changes
- [x] A fingerprint of `["{{ default }}"]` gives the same key as no fingerprint, a custom fingerprint gives a different key, and an empty list counts as absent
- [x] An event with neither an exception nor a message raises `ValueError`

## Plan

Stub the grouping function, add property and example tests for exception, message and fingerprint behavior, verify tests fail against the stub, then implement deterministic SHA-256 grouping and run project checks.

## Notes

Decided: hypothesis dependency -> retain the existing dev dependency, because it is already declared.

The new grouping tests fail against the stub: all eight error with NotImplementedError. Decided: exception component separator -> colon, because the ticket leaves the representation open and a simple readable separator suffices.

Reviewed: Complete diff inspected; make check passes (74 tests). In a temporary merge-base worktree, copied the new tests and supplied a grouping stub; unittest discover -s tests -p test_grouping.py failed with nine NotImplementedError errors.
1: pass - Hypothesis properties cover irrelevant fields and changes to type, module and function; all pass in make check and fail against the stub.
2: pass - test_fingerprints covers default, custom, empty and mixed fingerprints; passes in make check and fails against the stub.
3: pass - test_missing_exception_and_message checks ValueError; passes in make check and fails against the stub.

## Summary

Implemented deterministic event grouping with exception, message and fingerprint handling. Hypothesis was already a dev dependency. Tests fail against the stub and make check passes with 74 tests.

## History

- 2026-11-27T11:05:14Z golden-khaki-heron → todo
- 2026-11-27T11:05:16Z golden-khaki-heron: renumbered from TASK-NVH3DX
- 2026-11-27T12:26:18Z golden-teal-puffin todo → doing
- 2026-11-27T12:28:21Z golden-teal-puffin: changed notes; wrote the plan
- 2026-11-27T12:30:04Z golden-teal-puffin: changed notes
- 2026-11-27T12:30:53Z golden-teal-puffin: changed summary
- 2026-11-27T12:31:19Z golden-teal-puffin doing → review
- 2026-11-27T12:34:35Z open-coral-newt: changed notes; ticked acceptance criteria
- 2026-11-27T12:34:35Z open-coral-newt review → done
