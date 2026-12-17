# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-17

### Added

- Accept Sentry envelopes over HTTP and support attachments in the capture bridge.
- Inspect occurrences, group related errors and notify once per group until acknowledgement.

### Changed

- Compact captured exceptions and claim occurrences, and expose distinct error variants.
- Default events to the development environment and return an initialization context manager.
- Isolate development environments per worktree.

## [0.1.0] - 2026-09-21

### Added

- Capture Sentry SDK events locally and store envelopes durably without network access.
- Claim, redeliver and acknowledge errors, including recovery from interrupted claims and concurrent collectors.
- Provide coding-agent instructions and a capture bridge for non-Python applications.
- Package sump for installation, with compatibility and installed-package smoke tests.
- Publish verified distributions to PyPI using trusted publishing and a transactional release command.
