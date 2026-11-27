"""Tests for application-facing Sentry SDK initialization."""

import socket
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

import sentry_sdk
from sentry_sdk.envelope import Envelope

import sump
from sump._transport import LocalTransport


class InitializationTests(unittest.TestCase):
    def test_context_closes_client_without_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            registry = Path(temporary_directory) / "registry"
            with (
                patch.dict("os.environ", {"SUMP_STATE_DIR": str(registry)}),
                warnings.catch_warnings(),
            ):
                warnings.simplefilter("error")
                context = sump.init("example-app", default_integrations=False)
                with context as manager:
                    self.assertIs(manager, context)
                    sentry_sdk.capture_message("inside")
                sentry_sdk.capture_message("after")

            pending = registry / "projects" / "example-app" / "pending"
            events = [
                Envelope.deserialize(path.read_bytes()).get_event() for path in pending.iterdir()
            ]
            self.assertEqual([event["message"] for event in events], ["inside"])

    def test_initializes_real_sdk_with_project_transport_without_network(self) -> None:
        with patch.object(
            socket,
            "create_connection",
            side_effect=AssertionError("network access attempted"),
        ):
            sump.init("example-app", default_integrations=False)
            client = sentry_sdk.get_client()
            self.addCleanup(client.close)
            transport = client.transport

        self.assertIsInstance(transport, LocalTransport)
        self.assertEqual(transport.project, "example-app")
        self.assertIsNone(transport.parsed_dsn)

    def test_defaults_sentry_environment_to_development(self) -> None:
        with patch("sump._sdk.sentry_sdk.init") as sdk_init:
            sump.init("example-app", default_integrations=False)

        options = sdk_init.call_args.kwargs
        self.assertEqual(options["environment"], "development")
        self.assertIs(options["include_local_variables"], False)

    def test_excludes_local_variables_from_captured_exceptions_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            registry = Path(temporary_directory) / "registry"
            with patch.dict("os.environ", {"SUMP_STATE_DIR": str(registry)}):
                sump.init("example-app", default_integrations=False)
                self.addCleanup(sentry_sdk.get_client().close)
                oversized_local = {"venues": list(range(1_000))}
                try:
                    raise RuntimeError(f"failed with {len(oversized_local)} registry")
                except RuntimeError:
                    sentry_sdk.capture_exception()

            envelope_path = next((registry / "projects" / "example-app" / "pending").iterdir())
            event = Envelope.deserialize(envelope_path.read_bytes()).get_event()

        frames = event["exception"]["values"][0]["stacktrace"]["frames"]
        self.assertNotIn("vars", frames[-1])

    def test_forwards_unmanaged_sentry_options(self) -> None:
        with patch("sump._sdk.sentry_sdk.init") as sdk_init:
            sump.init(
                "example-app",
                default_integrations=False,
                environment="staging",
                include_local_variables=True,
            )

        options = sdk_init.call_args.kwargs
        self.assertEqual(options["default_integrations"], False)
        self.assertEqual(options["environment"], "staging")
        self.assertIs(options["include_local_variables"], True)
        self.assertIsInstance(options["transport"], LocalTransport)
        self.assertNotIn("dsn", options)

    def test_rejects_sentry_options_managed_by_sump(self) -> None:
        for option in ("dsn", "transport"):
            with self.subTest(option=option):
                with (
                    patch("sump._sdk.sentry_sdk.init") as sdk_init,
                    self.assertRaisesRegex(TypeError, option),
                ):
                    sump.init("example-app", **{option: None})

                sdk_init.assert_not_called()

    def test_rejects_invalid_projects_without_creating_registry(self) -> None:
        invalid_projects = (
            "",
            "Example-App",
            "example/app",
            "example app",
            "-example",
            "example-",
            "a" * 64,
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            registry = Path(temporary_directory) / "registry"
            with patch.dict("os.environ", {"SUMP_STATE_DIR": str(registry)}):
                for project in invalid_projects:
                    with self.subTest(project=project), self.assertRaises(ValueError):
                        sump.init(project)

            self.assertFalse(registry.exists())

    def test_rejects_non_string_project(self) -> None:
        with self.assertRaisesRegex(TypeError, "project must be a string"):
            sump.init(None)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
