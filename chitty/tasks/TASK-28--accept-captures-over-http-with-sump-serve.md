---
title: Accept captures over HTTP with `sump serve`
status: done
labels:
  - transport
  - cli
priority: medium
difficulty: medium
created: 2026-10-26
---

## Description

Code running in a Docker container cannot write the host's registry. Circuitry works around this by finding the state directory through the private `sump._registry.resolve_state_root` and bind-mounting it (`circuitry/Makefile:12`). This ticket is the host-side half of the replacement; TASK-33 adds the client side and relies on this contract.

Add `sump serve` (`src/sump/cli.py`), backed by a new `src/sump/_server.py`:
- `make_server(listen: str) -> ThreadingHTTPServer` parses `HOST:PORT` (port `0` picks a free port) and binds. The CLI reads `SUMP_LISTEN`, which is required and has no default, prints `listening on HOST:PORT` to stderr and calls `serve_forever`. Tests use `server.server_address`.
- `ingest(project: str, body: bytes) -> Path | None` validates the slug with `validate_project` (`src/sump/_sdk.py`), parses the body with `Envelope.deserialize` and stores it with `ProjectRegistry.from_environment(project).store`. Any exception from slug validation or parsing is re-raised as `BadRequest(ValueError)`. Storage errors are not wrapped.
- Routes: only `POST /projects/<slug>/envelopes` exists. Its responses:
  - 204, the only success status.
  - 400 for `BadRequest`.
  - 411 when `Content-Length` is missing.
  - 413 above a module constant `MAX_BODY_BYTES = 20 * 1024 * 1024`.
  - 405 for other methods on that path, and 404 for any other path.
  - 500 for anything else, with the traceback printed to stderr.
- Add `hypothesis` to the `dev` group if TASK-34 has not already.

The server has no authentication. Add one line to `README.md`: it accepts writes from anything that can reach it, so bind it to loopback (Docker Desktop on macOS reaches it through `host.docker.internal`) or to the Docker bridge address on Linux.

Out of scope: the client transport (TASK-33), TLS, authentication and daemonizing.

## Acceptance Criteria

- [ ] A serialized event envelope POSTed to `/projects/example-app/envelopes` on `make_server("127.0.0.1:0")` gets a 204 and is returned by `sump claim example-app`; a non-event envelope also gets a 204 and stores nothing
- [ ] Hypothesis property test: for any byte string, `ingest` either stores, returns `None`, or raises `BadRequest`; never another exception
- [ ] A URL-legal but invalid slug (for example `Example`) gets 400, a missing `Content-Length` 411, a body over `MAX_BODY_BYTES` 413, an unknown path 404 and a `GET` on the envelopes path 405, and none of them creates a pending occurrence
- [ ] `sump serve` with `SUMP_LISTEN` unset or malformed exits non-zero with an error naming the variable, before binding

## Plan

Add a failing regression for slash and other invalid hostname syntax before binding, validate IPv4 and hostname syntax at the configuration boundary, then run checks and hand off for review.

## Notes

Decided: non-decimal Content-Length -> 400, because it is a malformed request; HOST:PORT uses an IPv4 or hostname host, because the specified unbracketed format does not define IPv6 literals. Baseline test run against HEAD failed with ModuleNotFoundError for sump._server, before the implementation.

Review failed (tests): malformed host syntax is not covered and reaches binding instead of producing the required configuration error.
1: pass - `make check` passes `test_event_and_non_event`; applying `tests/test_server.py` at the merge base and running `python -m unittest discover -s tests -p test_server.py` fails with `ModuleNotFoundError: No module named sump._server`.
2: pass - `make check` passes the Hypothesis arbitrary-bytes test; the merge-base test run fails on the missing server module.
3: pass - `make check` passes `test_rejected_requests_do_not_store`; the merge-base test run fails on the missing server module.
4: fail - `SUMP_LISTEN=' :0' uv run python -m sump.cli serve` reaches `socket.bind` and exits with `socket.gaierror`, without naming `SUMP_LISTEN`. Validate malformed hosts before binding and add a test covering whitespace in the host and checking that binding is not attempted.

Regression test failed before the fix: whitespace hosts reached ThreadingHTTPServer. Decided: reject whitespace and non-printable host characters before binding, while leaving hostname resolution to the operating system.

Review failed (tests): malformed host syntax still reaches binding; the earlier review identified the same configuration-boundary gap.
1: pass - `make check` passes the event and non-event HTTP and claim test; running `tests/test_server.py` against the merge base fails with `ModuleNotFoundError: No module named sump._server`.
2: pass - `make check` passes the Hypothesis arbitrary-bytes test; the merge-base test run fails on the missing server module.
3: pass - `make check` passes the rejected request test; the merge-base test run fails on the missing server module.
4: fail - `SUMP_LISTEN='bad/host:0' .venv/bin/python -m sump.cli serve` reaches `socket.bind` and reports `socket.gaierror` without naming `SUMP_LISTEN`. A slash is not valid in an IPv4 address or hostname. Validate malformed host syntax before binding and add a test asserting no bind and an error naming the variable; the earlier review raised the same issue for whitespace hosts.

Regression test for invalid hostname syntax fails before the fix: bad/host reaches ThreadingHTTPServer. Decided: accept ASCII DNS hostname labels with an optional trailing dot, because the specified host is an IPv4 address or hostname and DNS labels exclude slash and other punctuation.

Reviewed: implementation and complete diff inspected; make check passes (60 tests).
1: pass - make check passes test_event_and_non_event; copied tests/test_server.py to a merge-base worktree and ran python -m unittest discover -s tests -p test_server.py, which failed with ModuleNotFoundError: No module named sump._server.
2: pass - make check passes the Hypothesis arbitrary-bytes test; the same merge-base test command failed on the missing server module.
3: pass - make check passes test_rejected_requests_do_not_store; the same merge-base test command failed on the missing server module.
4: pass - make check passes malformed and unset listen tests, including no-bind hostname assertions; the same merge-base test command failed on the missing server module.

## Summary

Validated listen hostnames before binding, including slash and invalid DNS labels. Regression failed before the fix; make check passes.

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:39Z golden-khaki-heron todo → planning
- 2026-11-27T11:02:27Z golden-khaki-heron: replaced notes; changed title, labels, difficulty, description, acceptance criteria
- 2026-11-27T11:02:27Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:02:57Z golden-khaki-heron: changed description
- 2026-11-27T11:06:03Z golden-khaki-heron: changed description, acceptance criteria
- 2026-11-27T11:06:03Z golden-khaki-heron cold-read → todo
- 2026-11-27T11:42:02Z lively-umber-badger todo → doing
- 2026-11-27T11:42:41Z lively-umber-badger: wrote the plan
- 2026-11-27T11:44:50Z lively-umber-badger: changed notes
- 2026-11-27T11:45:07Z lively-umber-badger: changed summary
- 2026-11-27T11:45:22Z lively-umber-badger doing → review
- 2026-11-27T11:48:06Z plucky-silver-urchin: changed acceptance criteria, notes
- 2026-11-27T11:48:06Z plucky-silver-urchin review → doing
- 2026-11-27T11:49:36Z plucky-coral-yellowhammer: wrote the plan
- 2026-11-27T11:50:10Z plucky-coral-yellowhammer: changed notes
- 2026-11-27T11:50:27Z plucky-coral-yellowhammer: changed summary
- 2026-11-27T11:50:39Z plucky-coral-yellowhammer doing → review
- 2026-11-27T11:53:22Z brisk-umber-gannet: changed acceptance criteria, notes
- 2026-11-27T11:53:22Z brisk-umber-gannet review → doing
- 2026-11-27T11:55:04Z eager-zinc-crane: wrote the plan
- 2026-11-27T11:55:20Z eager-zinc-crane: changed notes
- 2026-11-27T11:55:47Z eager-zinc-crane: changed summary
- 2026-11-27T11:55:59Z eager-zinc-crane doing → review
- 2026-11-27T11:57:55Z quick-ginger-zander: changed notes
- 2026-11-27T11:57:55Z quick-ginger-zander review → done
