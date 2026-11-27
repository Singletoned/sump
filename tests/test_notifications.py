"""Notification delivery and claim-cycle behavior."""

import json
import multiprocessing
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sentry_sdk

import sump
from sump._claims import acknowledge_claim, claim_project
from sump._grouping import group_key


def capture_worker(root: str, command: str) -> None:
    os.environ["SUMP_STATE_DIR"] = root
    os.environ["SUMP_NOTIFY_COMMAND"] = command
    with sump.init("notify", default_integrations=False):
        sentry_sdk.capture_message("same error")


class NotificationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / "output"
        self.script = self.root / "hook.py"
        self.script.write_text(
            "import pathlib, sys\n"
            "with pathlib.Path(sys.argv[1]).open('a') as f: f.write(sys.stdin.read() + '\\n')\n"
        )
        self.command = shlex.join([sys.executable, str(self.script), str(self.output)])
        environment = patch.dict(
            os.environ, {"SUMP_STATE_DIR": str(self.root), "SUMP_NOTIFY_COMMAND": self.command}
        )
        environment.start()
        self.addCleanup(environment.stop)
        sump.init("notify", default_integrations=False)
        self.addCleanup(sentry_sdk.get_client().close)

    def records(self) -> list[dict]:
        return [json.loads(line) for line in self.output.read_text().splitlines()]

    def test_concurrent_groups_and_acknowledgement(self) -> None:
        workers = [
            multiprocessing.get_context("spawn").Process(
                target=capture_worker, args=(str(self.root), self.command)
            )
            for _ in range(3)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(20)
            self.assertEqual(worker.exitcode, 0)
        sentry_sdk.capture_message("different error")
        records = self.records()
        self.assertEqual(len(records), 2)
        record = next(r for r in records if r["summary"] == "same error")
        self.assertEqual(record["schema_version"], 1)
        self.assertEqual(record["project"], "notify")
        self.assertEqual(record["group_key"], group_key({"message": "same error"}))
        self.assertEqual(len(record["occurrence_id"]), 32)
        self.assertTrue(record["captured_at"].endswith("Z"))
        claim = claim_project("notify")
        sentry_sdk.capture_message("same error")
        self.assertEqual(len(self.records()), 2)
        acknowledge_claim("notify", claim["claim_id"])
        sentry_sdk.capture_message("same error")
        self.assertEqual(len(self.records()), 3)
        self.assertEqual(claim_project("notify")["groups"][0]["count"], 2)

    def test_failed_command_retries_and_keeps_occurrences(self) -> None:
        for command, exception in [
            (
                shlex.join([sys.executable, "-c", "raise SystemExit(1)"]),
                subprocess.CalledProcessError,
            ),
            (
                shlex.join([sys.executable, "-c", "import time; time.sleep(2)"]),
                subprocess.TimeoutExpired,
            ),
        ]:
            with (
                self.subTest(exception=exception),
                patch.dict(os.environ, {"SUMP_NOTIFY_COMMAND": command}),
                patch("sump._registry.NOTIFY_TIMEOUT_SECONDS", 0.1),
                self.assertRaises(exception),
            ):
                sentry_sdk.capture_message(exception.__name__)
            sentry_sdk.capture_message(exception.__name__)
        self.assertEqual(len(self.records()), 2)
        self.assertEqual(sum(g["count"] for g in claim_project("notify")["groups"]), 4)

    def test_empty_command_rejected_after_storage(self) -> None:
        with (
            patch.dict(os.environ, {"SUMP_NOTIFY_COMMAND": ""}),
            self.assertRaisesRegex(ValueError, "must not be empty"),
        ):
            sentry_sdk.capture_message("empty")
        self.assertEqual(claim_project("notify")["groups"][0]["count"], 1)
