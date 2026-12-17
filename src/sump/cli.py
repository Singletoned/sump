"""Command-line interface for sump."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from sump._claims import acknowledge_claim, claim_project
from sump._inspect import list_project, show_occurrence
from sump._instructions import integration_instructions
from sump._sdk import capture_message
from sump._server import make_server


class _InstructionsAction(argparse.Action):
    """Print the Markdown guide without argparse reformatting it."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: object,
        option_string: str | None = None,
    ) -> NoReturn:
        sys.stdout.write(integration_instructions())
        parser.exit()


def parse_context_json(value: str) -> dict[str, object]:
    """Parse the structured context accepted by the non-Python capture bridge."""
    try:
        context = json.loads(value)
    except json.JSONDecodeError as error:
        raise argparse.ArgumentTypeError(f"invalid JSON: {error.msg}") from error

    if not isinstance(context, dict):
        raise argparse.ArgumentTypeError("context JSON must be an object")
    return context


def parse_attachment(value: str) -> tuple[str, bytes]:
    """Read an attachment before capturing an event."""
    path = Path(value)
    try:
        return path.name, path.read_bytes()
    except OSError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="sump",
        description="Record and collect local Sentry SDK errors.",
    )
    parser.add_argument(
        "--instructions",
        action=_InstructionsAction,
        nargs=0,
        help="Print integration and collection instructions for a coding agent",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    claim_parser = commands.add_parser(
        "claim",
        help="Claim pending errors for a project",
    )
    claim_parser.add_argument("project", help="Project slug whose errors should be claimed")
    acknowledge_parser = commands.add_parser(
        "acknowledge",
        help="Acknowledge and retain an active claim",
    )
    acknowledge_parser.add_argument("project", help="Project slug that owns the claim")
    acknowledge_parser.add_argument("claim_id", help="Claim ID returned by sump claim")
    list_parser = commands.add_parser("list", help="List recent errors without claiming them")
    list_parser.add_argument("project", help="Project slug to inspect")
    show_parser = commands.add_parser("show", help="Show an error without claiming it")
    show_parser.add_argument("project", help="Project slug to inspect")
    show_parser.add_argument("occurrence_id", help="Occurrence ID returned by sump list")
    capture_parser = commands.add_parser(
        "capture",
        help="Capture a local error message from a non-Python process",
    )
    capture_parser.add_argument("project", help="Project slug that owns the captured error")
    capture_parser.add_argument("--message", required=True, help="Error message to capture")
    capture_parser.add_argument(
        "--context-json",
        required=True,
        type=parse_context_json,
        help="Structured JSON object stored as Sentry context",
    )
    capture_parser.add_argument(
        "--attach",
        action="append",
        type=parse_attachment,
        default=[],
        metavar="PATH",
        help="Attach a file (repeatable)",
    )
    commands.add_parser("serve", help="Accept envelopes over HTTP")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the sump command-line interface."""
    parser = create_parser()
    arguments = parser.parse_args(argv)
    if arguments.command == "serve":
        listen = os.environ.get("SUMP_LISTEN", "")
        try:
            server = make_server(listen)
        except ValueError as error:
            parser.error(str(error))
        with server:
            host, port = server.server_address
            print(f"listening on {host}:{port}", file=sys.stderr, flush=True)
            server.serve_forever()
        return 0
    if arguments.command == "claim":
        result = claim_project(arguments.project)
    elif arguments.command == "acknowledge":
        result = acknowledge_claim(arguments.project, arguments.claim_id)
    elif arguments.command == "list":
        result = list_project(arguments.project)
    elif arguments.command == "show":
        result = show_occurrence(arguments.project, arguments.occurrence_id)
    elif arguments.command == "capture":
        result = {
            "event_id": capture_message(
                arguments.project,
                arguments.message,
                arguments.context_json,
                arguments.attach,
            )
        }
    else:
        raise AssertionError(f"unhandled command: {arguments.command}")

    json.dump(result, sys.stdout, sort_keys=True, separators=(",", ":"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
