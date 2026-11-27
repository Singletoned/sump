"""Read-only inspection and event summary tests."""

import json
import os
import tempfile
import unittest
import uuid
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from sentry_sdk.envelope import Envelope

from sump._claims import acknowledge_claim, claim_project
from sump._events import summarize_event
from sump._inspect import LIST_LIMIT, show_occurrence
from sump._registry import ProjectRegistry, RegistryCorruptionError
from sump.cli import main


class InspectTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "state"
        environment = patch.dict(os.environ, {"SUMP_STATE_DIR": str(self.root)})
        environment.start()
        self.addCleanup(environment.stop)
        self.registry = ProjectRegistry.from_environment("example")

    def store(self, number: int) -> Path:
        envelope = Envelope(headers={"event_id": str(number)})
        envelope.add_event({"message": f"error {number}"})
        timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=number)
        filename = f"{timestamp:%Y%m%dT%H%M%S.%fZ}-{uuid.UUID(int=number + 1).hex}.envelope"
        with patch("sump._registry._occurrence_filename", return_value=filename):
            path = self.registry.store(envelope)
        assert path is not None
        return path

    def command(self, *args: str) -> dict:
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(list(args)), 0)
        return json.loads(output.getvalue())

    def snapshot(self) -> dict[str, bytes | None]:
        return {
            str(path.relative_to(self.root)): path.read_bytes() if path.is_file() else None
            for path in self.root.rglob("*")
            if path.name != "project.lock"
        }

    def test_list_show_are_read_only_across_states_and_limit_reads(self) -> None:
        self.store(0)
        first = claim_project("example")
        acknowledge_claim("example", first["claim_id"])
        self.store(1)
        with patch("sump._claims._now", return_value=datetime(2020, 1, 1, tzinfo=timezone.utc)):
            claim_project("example")
        for number in range(2, 25):
            self.store(number)
        staging = self.registry.paths.staging / "interrupted"
        staging.mkdir(parents=True, exist_ok=True)
        (staging / "payload").write_bytes(b"not recovered")
        before = self.snapshot()
        from sump._claims import _read_occurrence

        with patch("sump._inspect._read_occurrence", wraps=_read_occurrence) as reader:
            result = self.command("list", "example")
            self.assertEqual(reader.call_count, LIST_LIMIT)
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["project"], "example")
        self.assertEqual(
            [r["summary"] for r in result["occurrences"]], [f"error {n}" for n in range(24, 4, -1)]
        )
        self.assertTrue(all(r["state"] == "pending" for r in result["occurrences"]))
        for number, state in [(0, "acknowledged"), (1, "claimed"), (24, "pending")]:
            record = self.command("show", "example", uuid.UUID(int=number + 1).hex)
            self.assertEqual(record["state"], state)
            self.assertEqual(record["event"]["message"], f"error {number}")
            self.assertEqual(record["envelope_headers"], {"event_id": str(number)})
            self.assertEqual(record["attachments"], [])
        self.assertEqual(before, self.snapshot())
        with self.assertRaises(FileNotFoundError):
            show_occurrence("example", uuid.uuid4().hex)

    def test_list_mixes_states_and_show_rejects_duplicate_id(self) -> None:
        self.store(0)
        claim = claim_project("example")
        acknowledge_claim("example", claim["claim_id"])
        self.store(1)
        claim_project("example")
        path = self.store(2)
        records = self.command("list", "example")["occurrences"]
        self.assertEqual(
            [(r["state"], r["summary"]) for r in records],
            [("pending", "error 2"), ("claimed", "error 1"), ("acknowledged", "error 0")],
        )
        duplicate = self.registry.paths.claimed / "duplicate" / path.name
        duplicate.parent.mkdir()
        duplicate.write_bytes(path.read_bytes())
        with self.assertRaises(RegistryCorruptionError):
            show_occurrence("example", uuid.UUID(int=3).hex)


class EventSummaryTests(unittest.TestCase):
    def test_event_shapes(self) -> None:
        cases = [
            (
                {"exception": {"values": [{"type": "Old"}, {"type": "Error", "value": "bad"}]}},
                "Error: bad",
            ),
            ({"exception": {"values": [{"type": "Error", "value": ""}]}}, "Error"),
            ({"logentry": {"formatted": "formatted", "message": "template"}}, "formatted"),
            ({"logentry": {"message": "template"}}, "template"),
            ({"message": "message"}, "message"),
        ]
        for event, expected in cases:
            with self.subTest(event=event):
                self.assertEqual(summarize_event(event), expected)
        with self.assertRaises(ValueError):
            summarize_event({})
