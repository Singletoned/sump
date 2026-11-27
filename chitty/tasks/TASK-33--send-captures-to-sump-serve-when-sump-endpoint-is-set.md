---
title: Send captures to `sump serve` when `SUMP_ENDPOINT` is set
status: cold-read
labels:
  - transport
priority: medium
difficulty: medium
depends_on:
  - TASK-28
created: 2026-11-27
moved_from: TASK-R62C56
---

## Description

This is the client half of container delivery; TASK-28 adds `sump serve`. Applications keep calling `sump.init` unchanged. When the `SUMP_ENDPOINT` environment variable is set (for example `http://host.docker.internal:PORT`), `sump.init` (`src/sump/_sdk.py`) uses a new `HttpTransport` in `src/sump/_transport.py` instead of `LocalTransport`.

`HttpTransport` POSTs each event envelope synchronously, using `urllib.request`, to `{SUMP_ENDPOINT}/projects/<project>/envelopes`. It skips non-event envelopes, as `ProjectRegistry.store` does. It raises on a connection failure or any response other than 204, so a delivery failure surfaces the way a storage failure does today (`tests/test_sentry_contract.py:76`). `sump capture` goes through `capture_message` and so uses it too.

Validate at `sump.init`: `SUMP_ENDPOINT` must be an `http` or `https` URL with a host and no path, query or fragment. Setting it together with `SUMP_STATE_DIR` is an error, because it would be unclear which store wins.

Keep the `--instructions` addition to a short note under integration step 5, within the 65-line cap in `tests/test_cli.py`, by tightening existing wording. The README gets a short containers section that shows `sump serve` on the host and `-e SUMP_ENDPOINT=...` in the container.

After landing, send circuitry a suggestion to replace its `SUMP_STATE_DIR` bind mount (`circuitry/Makefile:12` and `:38`) with `SUMP_ENDPOINT`.

No property test: the transport's behaviour is a small fixed set of response cases.

## Acceptance Criteria

- [ ] A subprocess with `SUMP_ENDPOINT` set to an in-test `sump serve`, no `SUMP_STATE_DIR` and `HOME` set to an empty temporary directory captures an exception that `sump claim` on the server's state root returns, and writes nothing under that `HOME`
- [ ] An unreachable endpoint or a non-204 response makes `sentry_sdk.capture_exception` raise; a malformed `SUMP_ENDPOINT`, or `SUMP_ENDPOINT` set together with `SUMP_STATE_DIR`, makes `sump.init` raise
- [ ] `--instructions` and `README.md` describe running a containerized application against `sump serve`

## History

- 2026-11-27T11:02:39Z golden-khaki-heron → cold-read
- 2026-11-27T11:02:49Z golden-khaki-heron: renumbered from TASK-R62C56
