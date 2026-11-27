---
id: TASK-28
title: Deliver captures from processes that can't reach the local store
status: To Do
assignee: []
created_date: '2026-10-26T21:42:00Z'
labels:
  - transport
dependencies: []
priority: medium
ordinal: 28000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Code running in a Docker container, or on another machine, can't write to the host's Sump store. Circuitry works around this by reading the private sump._registry.resolve_state_root and bind-mounting that directory into its scraper container, which ties the caller to where and how Sump stores things. Callers shouldn't need to know that: the store might one day be a web service. Give Sump a delivery path that only needs an address, for example a sump serve ingest endpoint on the host plus an SDK transport chosen by an environment variable (such as SUMP_ENDPOINT=http://host.docker.internal:PORT), so a container sends captures to the host's Sump without seeing its storage. The port comes from configuration, not a hard-coded default.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A process with only the endpoint configured (no SUMP_STATE_DIR, no shared filesystem) captures errors that sump claim on the host returns
- [ ] #2 The endpoint and its port are configured through environment variables, and a missing or unreachable endpoint is a loud error rather than a silent drop
- [ ] #3 --instructions describes how to integrate containerised processes
- [ ] #4 Callers no longer need sump._registry to find the store; circuitry's Makefile workaround can be removed
<!-- AC:END -->
