"""HTTP ingestion for local Sump registries."""

import re
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from sentry_sdk.envelope import Envelope

from sump._registry import ProjectRegistry
from sump._sdk import validate_project

MAX_BODY_BYTES = 20 * 1024 * 1024
ROUTE = re.compile(r"/projects/([^/]+)/envelopes\Z")
HOST_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\Z")


class BadRequest(ValueError):
    """The request contains an invalid project or envelope."""


def ingest(project: str, body: bytes) -> Path | None:
    """Validate and store an envelope, ignoring non-event envelopes."""
    try:
        validate_project(project)
        envelope = Envelope.deserialize(body)
    except Exception as error:
        raise BadRequest(str(error)) from error
    return ProjectRegistry.from_environment(project).store(envelope)


class _Handler(BaseHTTPRequestHandler):
    def __getattr__(self, name: str):
        if name.startswith("do_"):
            return self._handle
        raise AttributeError(name)

    def _handle(self) -> None:
        try:
            self._route()
        except BadRequest:
            self.send_error(400)
        except Exception:  # noqa: BLE001 - HTTP boundary reports unexpected failures
            traceback.print_exc()
            self.send_error(500)

    def _route(self) -> None:
        match = ROUTE.fullmatch(urlsplit(self.path).path)
        if match is None:
            self.send_error(404)
            return
        if self.command != "POST":
            self.send_error(405)
            return
        length = self.headers.get("Content-Length")
        if length is None:
            self.send_error(411)
            return
        if not length.isascii() or not length.isdecimal():
            raise BadRequest("invalid Content-Length")
        normalized = length.lstrip("0") or "0"
        if len(normalized) > len(str(MAX_BODY_BYTES)):
            self.send_error(413)
            return
        size = int(normalized)
        if size > MAX_BODY_BYTES:
            self.send_error(413)
            return
        ingest(unquote(match.group(1)), self.rfile.read(size))
        self.send_response(204)
        self.end_headers()


def make_server(listen: str) -> ThreadingHTTPServer:
    """Parse HOST:PORT and bind a threaded HTTP server."""
    host, separator, port = listen.rpartition(":")
    if (
        not separator
        or not host
        or len(host.rstrip(".")) > 253
        or any(not HOST_LABEL.fullmatch(label) for label in host.removesuffix(".").split("."))
        or not port.isascii()
        or not port.isdecimal()
    ):
        raise ValueError("SUMP_LISTEN must be HOST:PORT")
    normalized = port.lstrip("0") or "0"
    if len(normalized) > 5:
        raise ValueError("SUMP_LISTEN port must be between 0 and 65535")
    number = int(normalized)
    if number > 65535:
        raise ValueError("SUMP_LISTEN port must be between 0 and 65535")
    return ThreadingHTTPServer((host, number), _Handler)
