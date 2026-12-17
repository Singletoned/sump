---
title: Document the coding-agent collection workflow
status: done
labels:
  - documentation
  - owner:singletoned
priority: medium
depends_on:
  - TASK-10
  - TASK-12
created: 2026-09-12
---

## Description

Give developers and coding agents an exact contract for configuring applications and processing local errors safely.

### References

- IMPLEMENTATION_PLAN.md

## Acceptance Criteria

- [x] README instructions initialize an application with an explicit project slug
- [x] README examples show claim, repeated delivery, acknowledgement, and empty-result behavior
- [x] The schema_version 1 claim and acknowledgement fields are documented
- [x] The documentation states the 100-occurrence limit, 30-minute expiry, and at-least-once duplicate behavior
- [x] The default registry location, SUMP_STATE_DIR override, sensitive-data permissions, and indefinite retention are documented

## Plan

1. Replace the obsolete development placeholder with installation and explicit project-slug initialization instructions.
2. Document the coding-agent claim/retry/acknowledge loop, empty output, expiry, and at-least-once semantics.
3. Specify every schema-version-1 claim, occurrence, attachment, and acknowledgement field.
4. Document platform registry locations, SUMP_STATE_DIR, private permissions, sensitive data, indefinite retention, and fail-loud CLI behavior.

## Notes

Replaced the obsolete development placeholder with complete local-alpha installation, explicit project-slug initialization, normal Sentry capture, and fail-loud behavior guidance. Added the coding-agent claim/retry/acknowledge/drain workflow with representative non-empty, acknowledgement, and empty schema-version-1 JSON documents.

Documented all claim, occurrence, attachment, and acknowledgement fields; oldest-first 100-item batches; immutable 30-minute active claims; expiry and stale acknowledgement; at-least-once duplicate handling; and when downstream work is safe to acknowledge. Added macOS/Linux platformdirs locations, absolute SUMP_STATE_DIR overrides, 0700/0600 privacy, sensitive data cautions, indefinite acknowledged-record retention, retained expiry metadata, and unbounded alpha storage growth.

Validation: taidy processed README.md without incidental changes; all three JSON examples parse; required contract markers are present; make check passed 37 tests; package build passed.

Backlog.md ID: TASK-15

## Summary

Documented the complete application and coding-agent workflow, schema v1 contract, retry and expiry semantics, and private retained registry behavior.

## History

- 2026-09-12 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:29Z golden-khaki-heron done → archived
