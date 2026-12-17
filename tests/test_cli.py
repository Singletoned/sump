"""Tests for the sump command-line entry point."""

import base64
import errno
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from sump._claims import claim_project
from sump.cli import create_parser, main


class CommandLineTests(unittest.TestCase):
    def test_parser_uses_sump_program_name(self) -> None:
        self.assertEqual(create_parser().prog, "sump")

    def test_help_exits_successfully(self) -> None:
        output = StringIO()

        with redirect_stdout(output), self.assertRaises(SystemExit) as exit_context:
            main(["--help"])

        self.assertEqual(exit_context.exception.code, 0)
        self.assertIn("claim", output.getvalue())
        self.assertIn("capture", output.getvalue())
        self.assertIn("--instructions", output.getvalue())

    def test_instructions_need_no_project_and_cover_the_agent_workflow(self) -> None:
        output = StringIO()

        with redirect_stdout(output), self.assertRaises(SystemExit) as exit_context:
            main(["--instructions"])

        instructions = output.getvalue()
        self.assertEqual(exit_context.exception.code, 0)
        self.assertLessEqual(len(instructions.splitlines()), 65)
        self.assertNotIn("derive one stable project slug", instructions.lower())
        self.assertIn('project="PROJECT_SLUG"', instructions)
        self.assertIn("defaults event environment metadata to development", instructions)
        self.assertRegex(instructions, r"excludes stack-frame local\s+variables")
        self.assertIn("include_local_variables=True", instructions)
        self.assertIn("sump claim PROJECT_SLUG", instructions)
        self.assertIn("sump list PROJECT_SLUG", instructions)
        self.assertIn("sump show PROJECT_SLUG OCCURRENCE_ID", instructions)
        self.assertIn("--attach", instructions)
        self.assertIn("affected project's tracker", instructions)
        self.assertIn("`chitty guide`", instructions)
        self.assertIn("sump acknowledge PROJECT_SLUG CLAIM_ID", instructions)
        self.assertIn("metadata", instructions.lower())
        self.assertIn("ambiguous", instructions.lower())
        self.assertIn('"claim_id": null', instructions)
        self.assertIn('"groups": []', instructions)
        self.assertNotIn("deduplicate", instructions.lower())
        self.assertIn("100", instructions)
        self.assertIn("30 minutes", instructions)
        self.assertIn("at-least-once", instructions)
        self.assertIn("report", instructions.lower())
        self.assertRegex(instructions.lower(), r"needed\s+features")
        self.assertIn("silently work around", instructions.lower())

    def test_capture_records_a_message_with_structured_context(self) -> None:
        output = StringIO()

        with (
            tempfile.TemporaryDirectory() as temporary_directory,
            patch.dict("os.environ", {"SUMP_STATE_DIR": str(Path(temporary_directory))}),
            redirect_stdout(output),
        ):
            exit_code = main(
                [
                    "capture",
                    "example-app",
                    "--message",
                    "SQLite I/O error",
                    "--context-json",
                    '{"tool":"ctx_batch_execute"}',
                ]
            )
            claimed = claim_project("example-app")
            result = json.loads(output.getvalue())
            output.seek(0)
            output.truncate()
            main(["show", "example-app", claimed["groups"][0]["occurrence"]["occurrence_id"]])
            event = json.loads(output.getvalue())["event"]

        self.assertEqual(exit_code, 0)
        self.assertRegex(result["event_id"], r"^[0-9a-f]{32}$")
        self.assertEqual(event["message"], "SQLite I/O error")
        self.assertEqual(event["environment"], "development")
        self.assertEqual(
            event["contexts"]["sump"]["tool"],
            "ctx_batch_execute",
        )

    def test_capture_attaches_files_and_claim_returns_exact_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            log = root / "a.log"
            binary = root / "b.bin"
            log.write_bytes(b"log contents\n")
            binary.write_bytes(b"\xff\x00\x80")
            output = StringIO()
            with (
                patch.dict("os.environ", {"SUMP_STATE_DIR": str(root / "state")}),
                redirect_stdout(output),
            ):
                main(
                    [
                        "capture",
                        "example-app",
                        "--message",
                        "error",
                        "--context-json",
                        "{}",
                        "--attach",
                        str(log),
                        "--attach",
                        str(binary),
                    ]
                )
                output.seek(0)
                output.truncate()
                main(["claim", "example-app"])
                occurrence = json.loads(output.getvalue())["groups"][0]["occurrence"]
                output.seek(0)
                output.truncate()
                main(["show", "example-app", occurrence["occurrence_id"]])
            attachments = json.loads(output.getvalue())["attachments"]
            self.assertEqual(
                [
                    (item["filename"], base64.b64decode(item["content_base64"]))
                    for item in attachments
                ],
                [("a.log", b"log contents\n"), ("b.bin", b"\xff\x00\x80")],
            )

    def test_capture_rejects_unreadable_attachment_before_capture(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for path, error_number in ((root / "missing", errno.ENOENT), (root, errno.EISDIR)):
                with (
                    self.subTest(path=path),
                    patch.dict("os.environ", {"SUMP_STATE_DIR": str(root / "state")}),
                    redirect_stderr(StringIO()) as errors,
                    self.assertRaises(SystemExit) as exit_context,
                ):
                    main(
                        [
                            "capture",
                            "example-app",
                            "--message",
                            "error",
                            "--context-json",
                            "{}",
                            "--attach",
                            str(path),
                        ]
                    )
                self.assertNotEqual(exit_context.exception.code, 0)
                self.assertIn(str(path), errors.getvalue())
                self.assertIn(os.strerror(error_number), errors.getvalue())
                with patch.dict("os.environ", {"SUMP_STATE_DIR": str(root / "state")}):
                    self.assertEqual(claim_project("example-app")["groups"], [])

    def test_instructions_subcommand_is_rejected(self) -> None:
        errors = StringIO()

        with redirect_stderr(errors), self.assertRaises(SystemExit) as exit_context:
            main(["instructions"])

        self.assertEqual(exit_context.exception.code, 2)
        self.assertIn("invalid choice: 'instructions'", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
