---
title: Tighten the coding-agent instructions
status: done
labels:
  - cli
  - documentation
priority: high
owner: "@singletoned"
created: 2026-09-13
---

## Description

The argument-free instructions are complete but verbose and open with awkward implementation jargon. They should read as direct, useful operating instructions for both humans and coding agents.

### References

- TASK-18

## Acceptance Criteria

- [x] sump instructions opens with a direct description of what to do rather than asking the reader to derive a slug
- [x] The complete output is no more than 65 lines
- [x] The concise output retains setup, slug selection, claim, retry, acknowledgement, empty-result, duplicate, and improvement-reporting guidance
- [x] Tests and installed-wheel verification pass with the revised text

## Plan

1. Replace the long prompt with direct setup, collection, retry, acknowledgement, and feedback sections capped at 65 lines.
2. Phrase slug selection in terms of the project name and metadata, avoiding abstract jargon.
3. Strengthen CLI tests for the concise shape while preserving every required workflow marker.
4. Run formatting, checks, compatibility, and installed-wheel smoke verification.

## Notes

Rewrote the prompt around direct actions: choose the project name, install Sump, replace Sentry initialization, process claims, and report Sump issues. Removed the awkward “derive one stable project slug” opening and condensed repetitive explanation while retaining slug validation, SUMP_STATE_DIR consistency, local-only scope, raw event/attachment handling, durable backlog creation, acknowledgement, retry, expiry, duplicates, and feedback reporting.

Added regression expectations that the prompt stays at or below 65 lines and does not reintroduce the rejected phrase. The final output is 60 lines and 384 words, down from 93 lines before this task.

Validation: the new concision test failed against the previous 93-line prompt before the rewrite; all 39 tests pass; make smoke passed against the installed wheel in clean Python 3.10.20; the Sentry SDK compatibility matrix passed; git diff --check passed.

Backlog.md ID: TASK-19

## Summary

Replaced the verbose agent prompt with a direct 60-line setup, processing, and feedback guide.

## History

- 2026-09-13 → done
- 2026-11-27T10:42:02Z able-violet-heron: imported task
- 2026-11-27T11:07:30Z golden-khaki-heron done → archived
