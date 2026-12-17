"""Tests for claiming pending Sentry occurrences."""

import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from hypothesis import given
from hypothesis import strategies as st
from sentry_sdk.envelope import Envelope, Item

from sump._claims import (
    CLAIM_METADATA_FILENAME,
    acknowledge_claim,
    claim_project,
    compact_occurrence,
    event_variants,
)
from sump._events import summarize_event
from sump._registry import ProjectRegistry, RegistryCorruptionError
from sump.cli import main


class CompactOccurrenceTests(unittest.TestCase):
    @given(
        st.lists(st.integers(), max_size=20),
        st.one_of(st.none(), st.dictionaries(st.text(max_size=4), st.text(max_size=4), max_size=3)),
        st.one_of(st.none(), st.text()),
        st.one_of(st.none(), st.text()),
        st.one_of(st.none(), st.text()),
        st.booleans(),
        st.text(),
    )
    def test_projection_ignores_large_fields(
        self, numbers, tags, message, formatted, log_message, has_exception, noise
    ):
        frames = [{"function": str(n), "lineno": n, "vars": noise} for n in numbers]
        event = {
            "message": message,
            "logentry": {"formatted": formatted, "message": log_message},
            "breadcrumbs": [noise],
            "contexts": {"noise": noise},
            "extra": noise,
        }
        if tags is not None:
            event["tags"] = tags
        if has_exception:
            event["exception"] = {"values": [{"type": "Error", "stacktrace": {"frames": frames}}]}
        record = {
            "occurrence_id": "id",
            "captured_at": "time",
            "event": event,
            "envelope_headers": {"noise": noise},
            "attachments": [
                {"filename": "a", "content_type": "text/plain", "content_base64": noise}
            ],
        }
        result = compact_occurrence(record)
        self.assertEqual(
            set(result),
            {
                "occurrence_id",
                "captured_at",
                "message",
                "exception",
                "frames",
                "tags",
                "attachments",
            },
        )
        self.assertEqual(
            result["frames"],
            [{"function": str(n), "lineno": n} for n in numbers[-5:]] if has_exception else [],
        )
        self.assertEqual(result["message"], formatted or log_message or message)
        self.assertEqual(
            result["exception"], {"type": "Error", "value": None} if has_exception else None
        )
        self.assertEqual(result["tags"], tags or {})
        self.assertEqual(result["attachments"], [{"filename": "a", "content_type": "text/plain"}])
        event.update(breadcrumbs=[], contexts={}, extra=None)
        record["envelope_headers"] = {}
        record["attachments"][0]["content_base64"] = "changed"
        for frame in frames:
            frame["vars"] = "changed"
        self.assertEqual(compact_occurrence(record), result)

    def test_invalid_tags(self):
        with self.assertRaises(TypeError):
            compact_occurrence({"event": {"tags": None}})


class VariantTests(unittest.TestCase):
    @given(
        st.lists(
            st.tuples(
                st.text(max_size=8),
                st.text(min_size=1, max_size=8),
                st.one_of(
                    st.none(), st.dictionaries(st.text(max_size=4), st.text(max_size=4), max_size=3)
                ),
            ),
            max_size=30,
        )
    )
    def test_variants_match_first_seen_summary_and_tags(self, inputs) -> None:
        events = []
        for value, message, tags in inputs:
            event = {"message": message}
            if value:
                event["exception"] = {"values": [{"type": "ValueError", "value": value}]}
            if tags is not None:
                event["tags"] = tags
            events.append(event)
        expected = []
        for event in events:
            pair = (summarize_event(event), event.get("tags", {}))
            if pair not in expected:
                expected.append(pair)
        variants = event_variants(events)
        self.assertEqual([(v["summary"], v["tags"]) for v in variants], expected)
        self.assertEqual(sum(v["count"] for v in variants), len(events))
        for variant in variants:
            self.assertEqual(
                variant["count"],
                sum(
                    summarize_event(event) == variant["summary"]
                    and event.get("tags", {}) == variant["tags"]
                    for event in events
                ),
            )

    def test_non_object_tags_raise(self) -> None:
        with self.assertRaises(TypeError):
            event_variants([{"message": "error", "tags": None}])


class ClaimTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.state_root = Path(self.temporary_directory.name) / "state"
        environment = patch.dict(os.environ, {"SUMP_STATE_DIR": str(self.state_root)})
        environment.start()
        self.addCleanup(environment.stop)

    def store_occurrence(
        self,
        project: str,
        message: str,
        captured_at: datetime,
        occurrence_number: int,
        attachment: bytes | None = None,
    ) -> Path:
        envelope = Envelope(headers={"event_id": f"event-{occurrence_number}"})
        envelope.add_event(
            {
                "message": message,
                "sequence": occurrence_number,
                "breadcrumbs": [{"message": "crumb"}] * 100,
            }
        )
        if attachment is not None:
            envelope.add_item(
                Item(
                    payload=attachment,
                    type="attachment",
                    filename="diagnostic.bin",
                    content_type="application/octet-stream",
                )
            )
        filename = (
            f"{captured_at.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')}-"
            f"{uuid.UUID(int=occurrence_number + 1).hex}.envelope"
        )
        with patch("sump._registry._occurrence_filename", return_value=filename):
            stored_path = ProjectRegistry.from_environment(project).store(envelope)
        self.assertIsNotNone(stored_path)
        return stored_path

    def test_claim_command_returns_versioned_event_and_attachment_json(self) -> None:
        captured_at = datetime(2026, 1, 2, 3, 4, 5, 6000, tzinfo=timezone.utc)
        self.store_occurrence(
            "example-app",
            "attached event",
            captured_at,
            occurrence_number=7,
            attachment=b"binary contents",
        )
        output = StringIO()

        with redirect_stdout(output):
            exit_code = main(["claim", "example-app"])

        result = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(result["schema_version"], 3)
        self.assertEqual(result["project"], "example-app")
        self.assertIsInstance(result["claim_id"], str)
        self.assertIsInstance(result["claimed_at"], str)
        self.assertIsInstance(result["expires_at"], str)
        self.assertEqual(len(result["groups"]), 1)

        occurrence = result["groups"][0]["occurrence"]
        self.assertEqual(occurrence["occurrence_id"], uuid.UUID(int=8).hex)
        self.assertEqual(occurrence["captured_at"], "2026-01-02T03:04:05.006000Z")
        self.assertNotIn("envelope_headers", occurrence)
        self.assertNotIn("event", occurrence)
        self.assertEqual(occurrence["message"], "attached event")
        self.assertEqual(len(occurrence["attachments"]), 1)
        attachment = occurrence["attachments"][0]
        self.assertEqual(attachment["filename"], "diagnostic.bin")
        self.assertEqual(attachment["content_type"], "application/octet-stream")
        self.assertNotIn("content_base64", attachment)
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["show", "example-app", occurrence["occurrence_id"]]), 0)
        full = json.loads(output.getvalue())
        self.assertEqual(full["event"]["message"], "attached event")
        self.assertEqual(len(full["event"]["breadcrumbs"]), 100)
        self.assertEqual(
            base64.b64decode(full["attachments"][0]["content_base64"]), b"binary contents"
        )

        claim_directory = (
            self.state_root / "projects" / "example-app" / "claimed" / result["claim_id"]
        )
        metadata = json.loads((claim_directory / CLAIM_METADATA_FILENAME).read_text())
        self.assertEqual(metadata["claim_id"], result["claim_id"])
        self.assertEqual(metadata["project"], "example-app")

    def test_claim_includes_distinct_group_variants(self) -> None:
        registry = ProjectRegistry.from_environment("example-app")
        for index, source in enumerate(("alpha", "beta")):
            envelope = Envelope()
            envelope.add_event(
                {
                    "exception": {"values": [{"type": "ValueError", "value": source}]},
                    "tags": {"source": source},
                }
            )
            filename = f"20260101T00000{index}.000000Z-{uuid.UUID(int=index + 1).hex}.envelope"
            with patch("sump._registry._occurrence_filename", return_value=filename):
                registry.store(envelope)
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["claim", "example-app"]), 0)
        groups = json.loads(output.getvalue())["groups"]
        self.assertEqual(len(groups), 1)
        self.assertEqual(
            groups[0]["variants"],
            [
                {"summary": "ValueError: alpha", "tags": {"source": "alpha"}, "count": 1},
                {"summary": "ValueError: beta", "tags": {"source": "beta"}, "count": 1},
            ],
        )

    def test_claim_contains_only_oldest_hundred_for_requested_project(self) -> None:
        first_capture = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for sequence in range(101):
            self.store_occurrence(
                "example-app",
                f"event-{sequence}",
                first_capture + timedelta(seconds=sequence),
                occurrence_number=sequence,
            )
        self.store_occurrence(
            "other-app",
            "other project event",
            first_capture,
            occurrence_number=500,
        )

        result = claim_project("example-app")

        self.assertEqual(len(result["groups"]), 100)
        self.assertEqual(
            [
                int(group["occurrence"]["message"].removeprefix("event-"))
                for group in result["groups"]
            ],
            list(range(100)),
        )
        example_pending = self.state_root / "projects" / "example-app" / "pending"
        other_pending = self.state_root / "projects" / "other-app" / "pending"
        self.assertEqual(len(list(example_pending.iterdir())), 1)
        self.assertEqual(len(list(other_pending.iterdir())), 1)

    def test_groups_include_late_repeats_beyond_group_limit(self) -> None:
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for index in range(102):
            message = "event-0" if index == 101 else f"event-{index}"
            self.store_occurrence("example-app", message, start + timedelta(seconds=index), index)
        claim = claim_project("example-app")
        groups = claim["groups"]
        self.assertEqual(len(groups), 100)
        self.assertEqual(
            [g["occurrence"]["message"] for g in groups],
            [f"event-{i}" for i in range(100)],
        )
        self.assertEqual(groups[0]["count"], 2)
        self.assertEqual(groups[0]["occurrence"]["occurrence_id"], uuid.UUID(int=102).hex)
        self.assertLess(groups[0]["first_captured_at"], groups[0]["last_captured_at"])
        ids = [item for group in groups for item in group["occurrence_ids"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(group["count"] == len(group["occurrence_ids"]) for group in groups))
        self.assertEqual(len(ids), 101)

    def test_version_one_metadata_redelivers_and_acknowledges_all_group_members(self) -> None:
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.store_occurrence("example-app", "repeat", start, 1)
        self.store_occurrence("example-app", "repeat", start + timedelta(seconds=1), 2)
        claim = claim_project("example-app")
        directory = self.state_root / "projects" / "example-app" / "claimed" / claim["claim_id"]
        metadata = json.loads((directory / CLAIM_METADATA_FILENAME).read_text())
        self.assertEqual(metadata["schema_version"], 1)
        self.assertEqual(claim_project("example-app"), claim)
        self.assertEqual(claim["groups"][0]["count"], 2)
        self.assertEqual(acknowledge_claim("example-app", claim["claim_id"])["schema_version"], 1)
        retained = directory.parent.parent / "acknowledged" / claim["claim_id"]
        self.assertEqual(len(list(retained.glob("*.envelope"))), 2)

    def test_active_claim_is_redelivered_unchanged_and_new_event_stays_pending(self) -> None:
        first_capture = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.store_occurrence(
            "example-app",
            "first event",
            first_capture,
            occurrence_number=1,
        )
        self.store_occurrence(
            "example-app",
            "second event",
            first_capture + timedelta(seconds=1),
            occurrence_number=2,
        )
        original_claim = claim_project("example-app")
        self.store_occurrence(
            "example-app",
            "captured after claim",
            first_capture + timedelta(seconds=2),
            occurrence_number=3,
        )

        redelivered_claim = claim_project("example-app")

        self.assertEqual(redelivered_claim, original_claim)
        self.assertEqual(
            [group["occurrence"]["message"] for group in redelivered_claim["groups"]],
            ["first event", "second event"],
        )
        pending_directory = self.state_root / "projects" / "example-app" / "pending"
        pending_paths = list(pending_directory.iterdir())
        self.assertEqual(len(pending_paths), 1)
        pending_event = Envelope.deserialize(pending_paths[0].read_bytes()).get_event()
        self.assertEqual(pending_event["message"], "captured after claim")

    def test_multiple_active_claims_fail_plainly(self) -> None:
        self.store_occurrence(
            "example-app",
            "claimed event",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            occurrence_number=1,
        )
        claim = claim_project("example-app")
        claimed_directory = self.state_root / "projects" / "example-app" / "claimed"
        source = claimed_directory / claim["claim_id"]
        shutil.copytree(source, claimed_directory / "second-active-claim")

        with self.assertRaisesRegex(RegistryCorruptionError, "multiple active claims"):
            claim_project("example-app")

    def test_inconsistent_active_claim_metadata_is_registry_corruption(self) -> None:
        self.store_occurrence(
            "example-app",
            "claimed event",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            occurrence_number=1,
        )
        claim = claim_project("example-app")
        metadata_path = (
            self.state_root
            / "projects"
            / "example-app"
            / "claimed"
            / claim["claim_id"]
            / CLAIM_METADATA_FILENAME
        )
        metadata = json.loads(metadata_path.read_text())
        metadata["project"] = "wrong-project"
        metadata_path.write_text(json.dumps(metadata))

        with self.assertRaisesRegex(RegistryCorruptionError, "does not match"):
            claim_project("example-app")

    def assert_interrupted_claim_recovers(self, fail_after_moves: int) -> None:
        occurrence_count = 3
        with tempfile.TemporaryDirectory() as directory:
            state_root = Path(directory) / "state"
            with patch.dict(os.environ, {"SUMP_STATE_DIR": str(state_root)}):
                first_capture = datetime(2026, 1, 1, tzinfo=timezone.utc)
                for sequence in range(occurrence_count):
                    self.store_occurrence(
                        "example-app",
                        f"event-{sequence}",
                        first_capture + timedelta(seconds=sequence),
                        occurrence_number=sequence,
                    )

                pending_directory = state_root / "projects" / "example-app" / "pending"
                staging_directory = state_root / "projects" / "example-app" / "staging"
                claimed_directory = state_root / "projects" / "example-app" / "claimed"
                real_replace = os.replace
                moved_count = 0

                def interrupt_replace(
                    source: str | os.PathLike[str],
                    destination: str | os.PathLike[str],
                ) -> None:
                    nonlocal moved_count
                    source_path = Path(source)
                    if source_path.parent == pending_directory:
                        if moved_count == fail_after_moves:
                            raise OSError("simulated claim interruption")
                        real_replace(source, destination)
                        moved_count += 1
                        return
                    if source_path.parent == staging_directory and moved_count == fail_after_moves:
                        raise OSError("simulated claim interruption")
                    real_replace(source, destination)

                with (
                    patch("sump._claims.os.replace", side_effect=interrupt_replace),
                    self.assertRaisesRegex(OSError, "simulated claim interruption"),
                ):
                    claim_project("example-app")

                self.assertEqual(list(claimed_directory.iterdir()), [])
                recovered_claim = claim_project("example-app")
                self.assertEqual(
                    [group["occurrence"]["message"] for group in recovered_claim["groups"]],
                    ["event-0", "event-1", "event-2"],
                )
                self.assertEqual(list(staging_directory.iterdir()), [])

    def test_interrupted_claims_recover_every_occurrence(self) -> None:
        for fail_after_moves in range(4):
            with self.subTest(fail_after_moves=fail_after_moves):
                self.assert_interrupted_claim_recovers(fail_after_moves)

    def test_empty_project_returns_versioned_empty_claim(self) -> None:
        self.assertEqual(
            claim_project("empty-project"),
            {
                "schema_version": 3,
                "project": "empty-project",
                "claim_id": None,
                "claimed_at": None,
                "expires_at": None,
                "groups": [],
            },
        )

    def test_malformed_envelope_command_fails_with_traceback(self) -> None:
        stored_path = self.store_occurrence(
            "example-app",
            "will be malformed",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            occurrence_number=1,
        )
        stored_path.write_bytes(b"not a Sentry envelope")
        command = Path(sys.executable).parent / "sump"

        completed = subprocess.run(
            [command, "claim", "example-app"],
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout, "")
        self.assertIn("Traceback", completed.stderr)
        self.assertIn("JSONDecodeError", completed.stderr)


if __name__ == "__main__":
    unittest.main()
