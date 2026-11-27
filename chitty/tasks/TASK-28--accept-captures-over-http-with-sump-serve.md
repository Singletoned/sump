---
title: Accept captures over HTTP with `sump serve`
status: cold-read
labels:
  - transport
  - cli
priority: medium
difficulty: medium
created: 2026-10-26
---

## Description

Code running in a Docker container cannot write the host's registry. Circuitry works around this by finding the state directory through the private `sump._registry.resolve_state_root` and bind-mounting it (`circuitry/Makefile:12`). This ticket is the host-side half of the replacement. TASK-33 adds the client side.

Add `sump serve` (`src/sump/cli.py`), backed by a new `src/sump/_server.py`; stub its names first. It runs a stdlib `http.server.ThreadingHTTPServer` on `SUMP_LISTEN`, given as `HOST:PORT`. The variable is required and has no default. Port `0` picks a free port, and the bound address goes to stderr on startup.

`POST /projects/<slug>/envelopes` takes a raw Sentry envelope body. Keep the logic in a pure-ish `ingest(project: str, body: bytes) -> Path | None`: it validates the slug with `validate_project`, parses the body with `Envelope.deserialize`, and stores it with `ProjectRegistry.from_environment(project).store`. Return 204 when the body is stored, or when it is a non-event envelope that is ignored as the transport ignores it. Return 400 for bad input and 404/405 otherwise. A storage failure returns 500 and prints a traceback to the server's stderr.

The server has no authentication. Document in `README.md` that it accepts writes from anything that can reach it, so it should be bound to loopback (Docker Desktop on macOS reaches the host's loopback through `host.docker.internal`) or to the Docker bridge address on Linux.

Out of scope: the client transport (TASK-33), TLS, authentication and daemonizing.

No property test: the endpoint's behaviour is a small fixed set of request cases over the existing store.

## Acceptance Criteria

- [ ] With `SUMP_LISTEN=127.0.0.1:0`, a serialized event envelope POSTed to `/projects/example-app/envelopes` gets a 204 and is returned by `sump claim example-app`
- [ ] An invalid project slug, a malformed body, or any other method or path gets a 4xx and stores nothing
- [ ] `sump serve` with `SUMP_LISTEN` unset or malformed exits non-zero with an error naming the variable, before binding

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:39Z golden-khaki-heron todo → planning
- 2026-11-27T11:02:27Z golden-khaki-heron: replaced notes; changed title, labels, difficulty, description, acceptance criteria
- 2026-11-27T11:02:27Z golden-khaki-heron planning → cold-read
- 2026-11-27T11:02:57Z golden-khaki-heron: changed description
