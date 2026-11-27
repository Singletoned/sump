"""HTTP ingestion contract tests."""

import http.client
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from hypothesis import given, settings
from hypothesis import strategies as st
from sentry_sdk.envelope import Envelope

from sump._server import MAX_BODY_BYTES, BadRequest, ingest, make_server
from sump.cli import main


class ServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        env = patch.dict(os.environ, {"SUMP_STATE_DIR": self.directory.name})
        env.start()
        self.addCleanup(env.stop)
        self.server = make_server("127.0.0.1:0")
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.close_server)

    def close_server(self) -> None:
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def request(self, method: str, path: str, body: bytes = b"", headers=None) -> int:
        connection = http.client.HTTPConnection(*self.server.server_address)
        try:
            connection.request(method, path, body, headers or {})
            response = connection.getresponse()
            response.read()
            return response.status
        finally:
            connection.close()

    def test_event_and_non_event(self) -> None:
        event = Envelope()
        event.add_event({"event_id": "a" * 32, "message": "hello"})
        path = "/projects/example-app/envelopes"
        self.assertEqual(self.request("POST", path, event.serialize()), 204)
        self.assertEqual(self.request("POST", path, Envelope().serialize()), 204)
        result = subprocess.run(
            [sys.executable, "-m", "sump.cli", "claim", "example-app"],
            capture_output=True,
            text=True,
            check=True,
        )
        import json

        occurrences = [g["occurrence"] for g in json.loads(result.stdout)["groups"]]
        self.assertEqual(len(occurrences), 1)
        self.assertEqual(occurrences[0]["event"]["message"], "hello")

    def test_rejected_requests_do_not_store(self) -> None:
        path = "/projects/example-app/envelopes"
        self.assertEqual(self.request("POST", "/projects/Example/envelopes"), 400)
        connection = http.client.HTTPConnection(*self.server.server_address)
        connection.putrequest("POST", path)
        connection.endheaders()
        self.assertEqual(connection.getresponse().status, 411)
        connection.close()
        self.assertEqual(
            self.request("POST", path, headers={"Content-Length": str(MAX_BODY_BYTES + 1)}), 413
        )
        self.assertEqual(self.request("POST", "/unknown"), 404)
        self.assertEqual(self.request("GET", path), 405)
        self.assertFalse((Path(self.directory.name) / "projects").exists())

    def test_storage_error_is_500(self) -> None:
        with patch("sump._server.ProjectRegistry.from_environment", side_effect=OSError("disk")):
            with redirect_stderr(StringIO()) as errors:
                self.assertEqual(self.request("POST", "/projects/example/envelopes", b"{}\n"), 500)
            self.assertIn("OSError: disk", errors.getvalue())


class IngestTests(unittest.TestCase):
    @given(st.binary())
    @settings(max_examples=300, deadline=None)
    def test_arbitrary_bytes(self, body: bytes) -> None:
        with (
            tempfile.TemporaryDirectory() as root,
            patch.dict(os.environ, {"SUMP_STATE_DIR": root}),
        ):
            try:
                result = ingest("example-app", body)
                self.assertTrue(result is None or result.is_file())
            except BadRequest:
                pass

    def test_storage_errors_propagate(self) -> None:
        with (
            patch("sump._server.ProjectRegistry.from_environment", side_effect=OSError("disk")),
            self.assertRaisesRegex(OSError, "disk"),
        ):
            ingest("example", b"{}\n")

    def test_serve_announces_bound_address(self) -> None:
        server = make_server("127.0.0.1:0")
        address = server.server_address
        with (
            patch.dict(os.environ, {"SUMP_LISTEN": "127.0.0.1:0"}),
            patch("sump.cli.make_server", return_value=server),
            patch.object(server, "serve_forever"),
            redirect_stderr(StringIO()) as output,
        ):
            self.assertEqual(main(["serve"]), 0)
        self.assertIn(f"listening on {address[0]}:{address[1]}", output.getvalue())

    def test_whitespace_host_rejected_before_binding(self) -> None:
        for value in (" :0", " localhost:0", "local host:0", "localhost\t:0"):
            with (
                self.subTest(value=value),
                patch("sump._server.ThreadingHTTPServer") as server,
                self.assertRaisesRegex(ValueError, "SUMP_LISTEN"),
            ):
                make_server(value)
            server.assert_not_called()

    def test_invalid_hostname_rejected_before_binding(self) -> None:
        for value in ("bad/host:0", "bad@host:0", "-host:0", "host..name:0"):
            with (
                self.subTest(value=value),
                patch("sump._server.ThreadingHTTPServer") as server,
                self.assertRaisesRegex(ValueError, "SUMP_LISTEN"),
            ):
                make_server(value)
            server.assert_not_called()

    def test_listen_setting_rejected_before_binding(self) -> None:
        for value in (
            None,
            "",
            "localhost",
            ":123",
            "localhost:-1",
            "localhost:65536",
            " :0",
            "bad/host:0",
        ):
            env = os.environ.copy()
            env.pop("SUMP_LISTEN", None)
            if value is not None:
                env["SUMP_LISTEN"] = value
            result = subprocess.run(
                [sys.executable, "-m", "sump.cli", "serve"],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SUMP_LISTEN", result.stderr)
