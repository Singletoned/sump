---
title: Deliver captures from processes that can't reach the local store
status: planning
labels:
  - transport
priority: medium
created: 2026-10-26
---

## Description

Code running in a Docker container, or on another machine, can't write to the host's Sump store. Circuitry works around this by reading the private sump._registry.resolve_state_root and bind-mounting that directory into its scraper container, which ties the caller to where and how Sump stores things. Callers shouldn't need to know that: the store might one day be a web service. Give Sump a delivery path that only needs an address, for example a sump serve ingest endpoint on the host plus an SDK transport chosen by an environment variable (such as SUMP_ENDPOINT=http://host.docker.internal:PORT), so a container sends captures to the host's Sump without seeing its storage. The port comes from configuration, not a hard-coded default.

## Acceptance Criteria

- [ ] A process with only the endpoint configured (no SUMP_STATE_DIR, no shared filesystem) captures errors that sump claim on the host returns
- [ ] The endpoint and its port are configured through environment variables, and a missing or unreachable endpoint is a loud error rather than a silent drop
- [ ] --instructions describes how to integrate containerised processes
- [ ] Callers no longer need sump._registry to find the store; circuitry's Makefile workaround can be removed

## Notes

Backlog.md ID: TASK-28

## History

- 2026-10-26 → todo
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T10:59:39Z golden-khaki-heron todo → planning
