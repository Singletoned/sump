# sump

[![Check](https://img.shields.io/github/actions/workflow/status/Singletoned/sump/check.yml?branch=main)](https://github.com/Singletoned/sump/actions/workflows/check.yml) [![PyPI](https://img.shields.io/pypi/v/sump)](https://pypi.org/project/sump/) [![Python](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2FSingletoned%2Fsump%2Fmain%2Fpyproject.toml)](https://github.com/Singletoned/sump/blob/main/pyproject.toml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/Singletoned/sump/blob/main/LICENSE)

A Sentry SDK transport that records Python errors in a machine-local registry for coding agents to collect. It replaces Sentry's network transport; it is not a production monitoring service and does not send events to hosted or self-hosted Sentry.

## Demo

```console
$ mkdir -p tmp/demo
$ export SUMP_STATE_DIR="$PWD/tmp/demo"
$ printf 'import sump\nsump.init(project="example-app")\nraise RuntimeError("Demo failure")\n' > tmp/demo.py
$ python tmp/demo.py
Traceback (most recent call last):
  ...
RuntimeError: Demo failure
$ sump list example-app
{"occurrences":[{"captured_at":"2026-12-17T21:22:36.156844Z","occurrence_id":"4f03c8a6a47144d487671a12173bb5ac","state":"pending","summary":"RuntimeError: Demo failure"}],"project":"example-app","schema_version":1}
$ sump claim example-app
{"claim_id":"9ebf3f35998c40208e8b5d7e0c4d8879", ...}
$ sump acknowledge example-app 9ebf3f35998c40208e8b5d7e0c4d8879
{"acknowledged":true,"claim_id":"9ebf3f35998c40208e8b5d7e0c4d8879","project":"example-app","schema_version":1}
```

Before acknowledging a real claim, save its groups as durable work in your tracker.

## Install

sump supports macOS and Linux, Python 3.10 or newer, and `sentry-sdk>=2.0.0,<3`. Its transport contract is tested against Sentry SDK 2.0.0 and the current version locked by this project.

Install sump from PyPI with uv or pip:

```console
uv add sump
# or
python -m pip install sump
```

## Quick start

Initialize sump once with an explicit, stable project slug, then use normal `sentry_sdk` capture APIs and integrations:

```python
import sentry_sdk
import sump

sump.init(
    project="example-app",
    # Other Sentry SDK options are forwarded unchanged.
    default_integrations=True,
)

sentry_sdk.capture_message("Example failure")

try:
    raise RuntimeError("Example exception")
except RuntimeError:
    sentry_sdk.capture_exception()
```

`sump serve` reads `SUMP_LISTEN=HOST:PORT` and accepts writes from anything that can reach it; bind to loopback (Docker Desktop on macOS reaches it through `host.docker.internal`) or the Docker bridge address on Linux.

Project slugs contain 1–63 lowercase ASCII letters, numbers, dots, underscores, or hyphens and must begin and end with a letter or number. sump rejects invalid slugs and caller-supplied `dsn` or `transport` options. When omitted, the Sentry `environment` defaults to `development`; pass an explicit value when another local environment label is useful. sump also excludes stack-frame local variables by default to keep stored events and claim output compact; pass `include_local_variables=True` to opt into full locals. Storage failures propagate from synchronous capture calls rather than pretending an event was recorded.

sump stores message and error event envelopes, including attachments. Transactions, sessions, metrics, profiles, and check-ins are not collected.

## Non-Python capture bridge

A development tool that cannot import the Python SDK can send an error-level message through the
installed CLI. Pass a JSON object with the relevant structured diagnostic context:

```console
sump capture example-app \
  --message "SQLite I/O error" \
  --context-json '{"tool":"ctx_batch_execute"}' \
  --attach tmp/error.log
```

Use `--attach PATH` repeatedly to include files; each is stored with its basename and exact bytes.
The command writes `{"event_id":"..."}` to stdout after synchronous local capture. A non-zero
exit means the error was not recorded and must be surfaced to the calling tool. This bridge records
a message rather than replacing native SDK initialization or framework exception integrations.

## Give instructions to a coding agent

Generate a self-contained integration and collection prompt without needing to know a project slug first:

```console
sump --instructions
```

The Markdown output tells an agent how to derive a stable project slug, install and initialize sump, preserve existing Sentry integrations, claim and acknowledge errors safely, handle retries and duplicates, and report shortcomings or needed features to the user so they can be improved in sump.

## Coding-agent collection workflow

### 1. Claim errors

```console
sump claim example-app
```

A successful command writes one schema-version-3 JSON document to stdout. A non-empty response contains the 100 oldest pending groups at most, including every pending occurrence in each group:

```json
{
  "schema_version": 3,
  "project": "example-app",
  "claim_id": "15cc282473f74ef49d205f333e2d6592",
  "claimed_at": "2026-02-03T04:05:06Z",
  "expires_at": "2026-02-03T04:35:06Z",
  "groups": [
    {
      "group_key": "example-key",
      "count": 1,
      "first_captured_at": "2026-02-03T04:00:00.000000Z",
      "last_captured_at": "2026-02-03T04:00:00.000000Z",
      "occurrence_ids": ["af085e126c9e4bd6a3de86313a6537ab"],
      "variants": [{"summary": "Example failure", "tags": {}, "count": 1}],
      "occurrence": {
        "occurrence_id": "af085e126c9e4bd6a3de86313a6537ab",
        "captured_at": "2026-02-03T04:00:00.000000Z",
        "message": "Example failure",
        "exception": null,
        "frames": [],
        "tags": {},
        "attachments": [
          {
            "filename": "diagnostic.txt",
            "content_type": "text/plain"
          }
        ]
      }
    }
  ]
}
```

To inspect errors without claiming them, run `sump list example-app` for the 20 newest
pending, claimed, and acknowledged occurrences with summaries. Use
`sump show example-app OCCURRENCE_ID` for the full occurrence, including its state and
attachments. Neither command recovers expired claims or changes occurrence state.

Before acknowledging the claim, save the groups as durable work in the affected project's tracker. For a Chitty project, run `chitty guide` and create or update tickets in that project.

### 2. Retry safely

If processing is interrupted, run the same claim command again:

```console
sump claim example-app
```

For 30 minutes from `claimed_at`, sump returns the same active `claim_id`, immutable timestamps, and ordered groups. Events captured after that claim was created stay pending for a later claim.

At `expires_at`, the claim is abandoned. Its occurrences become eligible immediately and the next claim returns them under a new claim ID. Delivery is therefore **at least once**: agents must tolerate duplicate occurrences, particularly after expiry or an uncertain interruption. sump favors duplicates over silently losing captured errors.

### 3. Acknowledge durable downstream work

After the claim's occurrences are safely represented downstream, acknowledge it:

```console
sump acknowledge example-app 15cc282473f74ef49d205f333e2d6592
```

The response is:

```json
{
  "schema_version": 1,
  "project": "example-app",
  "claim_id": "15cc282473f74ef49d205f333e2d6592",
  "acknowledged": true
}
```

Acknowledgement is idempotent: repeating the command returns the same successful shape. Acknowledging a claim that expired and was recovered fails explicitly as stale; claim again and reconcile possible duplicates. Unknown projects and claim IDs also fail.

Acknowledgement means the occurrences are durably represented downstream. Fixes can happen afterward without holding the claim open.

### 4. Continue until empty

After acknowledgement, claim again to receive the next batch. When no occurrence is eligible, sump returns:

```json
{
  "schema_version": 3,
  "project": "example-app",
  "claim_id": null,
  "claimed_at": null,
  "expires_at": null,
  "groups": []
}
```

## Claim schema version 3

Claim documents contain:

- `schema_version`: integer `3`.
- `project`: the requested project slug.
- `claim_id`: a lowercase UUID string, or `null` for an empty result.
- `claimed_at`: the UTC claim timestamp, or `null` for an empty result.
- `expires_at`: the UTC timestamp 30 minutes after `claimed_at`, or `null` for an empty result.
- `groups`: an oldest-first array containing no more than 100 groups.

Each group contains `group_key`, `count`, `first_captured_at`, `last_captured_at`,
`occurrence_ids` in capture order, `variants`, and `occurrence`, the newest compact
record. It contains the ID, capture time, message, exception type and value, last five
exception frames (selected source fields), tags, and attachment filenames and content
types. Use `sump show PROJECT OCCURRENCE_ID` for full events and attachment contents.
`variants` lists each distinct event summary and tags object with its count,
ordered by first occurrence. Missing tags become `{}`; non-object tags cause claims
to fail until the event is removed. Group size is unbounded.

To split a group by source, set Sentry's `scope.fingerprint` to
`["{{ default }}", source]` when capturing the event. sump replaces `{{ default }}`
with the default group key, preserving normal grouping while separating sources.

Each occurrence record contains:

- `occurrence_id`: the stable lowercase UUID assigned at capture.
- `captured_at`: the UTC capture timestamp assigned at capture.
- `envelope_headers`: the raw Sentry envelope header object.
- `event`: the raw Sentry event object.
- `attachments`: attachment records in envelope order. Each has `filename`, `content_type`, and Base64-encoded bytes in `content_base64`.

Acknowledgement documents contain `schema_version`, `project`, `claim_id`, and the boolean `acknowledged` field.

Successful claim and acknowledgement commands reserve stdout for JSON; `sump --instructions` writes Markdown. Invalid input, malformed registry data, permission failures, stale claims, and storage failures exit non-zero with a traceback on stderr.

## Notifications

Set `SUMP_NOTIFY_COMMAND` in the process storing events (the application or
`sump serve`) to run a notification command once per error group until its claim
is acknowledged. The command is split like shell arguments but runs without a
shell. Empty values are rejected. It receives a JSON object on standard input:

```json
{"schema_version": 1, "project": "example", "group_key": "<sha256>",
 "occurrence_id": "<uuid>", "captured_at": "2026-01-01T00:00:00Z",
 "summary": "Error description"}
```

The command has ten seconds to finish. A non-zero exit or timeout raises a
storage error while retaining the occurrence; the next occurrence retries.
Occurrences captured while a claim is open do not notify again until after
acknowledgement. Direct captures propagate failures; integrations such as
logging may swallow them.

## Registry storage and security

The default registry root is selected by `platformdirs`:

- macOS: `~/Library/Application Support/sump`
- Linux: `$XDG_STATE_HOME/sump`, normally `~/.local/state/sump`

For isolated development or tests, set an absolute override before starting the application and collector:

```console
export SUMP_STATE_DIR=/absolute/path/to/isolated-sump-state
```

Empty and relative overrides are rejected. Applications normally should not need this setting; the shared default location is intentionally hidden behind sump.

Sentry events can contain source code, request values, user details, and attachment contents. sump creates managed directories with mode `0700` and records and lock files with mode `0600`, denying group and world access. Keep the registry local and do not place it in a shared or synchronized directory.

Acknowledged envelopes and metadata are retained indefinitely for audit and debugging. Expired-claim metadata is also retained so stale acknowledgements remain identifiable. The alpha has no automatic cleanup, quota, or sump-specific attachment-size limit, so registry growth and available disk space remain the user's responsibility.

## Development

For sump development itself, clone the repository and run:

```console
make setup
make check
make build
make smoke
```

Make targets use the checkout's `.venv`, even when another virtual environment is active, so separate worktrees do not share an editable installation. For direct `uv` commands, set `UV_PROJECT_ENVIRONMENT=.venv` if your shell overrides it.

The [check workflow](.github/workflows/check.yml) runs `make check` and `make compatibility` on every push to `main` and every pull request.

The [`Makefile`](Makefile) is intended to remain compatible with [mate](https://github.com/Singletoned/make-mate) while continuing to work with plain `make`.

`make smoke` first runs the checks and build, then installs the wheel into a clean temporary Python 3.10 environment. It captures a real exception with socket connections prohibited and verifies claim, identical redelivery, acknowledgement, retained records, and the final empty result through the installed command.

### Repository tickets

sump tracks development work with Chitty in [`chitty/tasks/`](chitty/tasks/). With the `chitty`
CLI installed, run `chitty guide` for the workflow, `chitty list` for active tickets, or
`chitty list --all` to include deferred and completed tickets. Use `chitty check` to validate them.
Chitty is not required to run sump.

## Releasing

Releases are published from version tags by [the GitHub Actions release workflow](.github/workflows/release.yml). The repository must have a `pypi` environment and a matching PyPI Trusted Publisher for the `release.yml` workflow. No PyPI token is stored in GitHub.

Add entries under `Unreleased` in `CHANGELOG.md` as changes land, under Keep a Changelog headings (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`). To release, run this from a clean `main` branch that contains `origin/main`:

```console
mate release
```

The command picks the next version from those headings: `Fixed` or `Security` alone bump the patch version, any other heading bumps the minor version, and from 1.0.0 `Removed` bumps the major version. Give a version, such as `mate release 0.3.0rc1`, to choose it yourself. It then files the `Unreleased` entries under the new version with today's date (unless `CHANGELOG.md` already has a section for it), updates `pyproject.toml` and `uv.lock`, runs compatibility and smoke verification, creates the release commit and annotated tag, then atomically pushes `main`, including any unpushed commits, and the tag. A failed release restores the original local changelog, version, commit, and tag. The GitHub workflow verifies the distributions again before publishing, gives OIDC permission only to the publish job, and creates a GitHub Release using the changelog section.

## License

sump is released under the [MIT License](LICENSE).
