import hashlib
import json
import unittest

from hypothesis import given
from hypothesis import strategies as st

from sump._grouping import group_key


def digest(parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def exception_event():
    return {
        "exception": {
            "values": [
                {"type": "Earlier"},
                {
                    "type": "Error",
                    "value": "detail",
                    "stacktrace": {
                        "frames": [
                            {"module": "app", "function": "run", "in_app": True},
                            {"module": "library", "function": "call", "in_app": False},
                        ]
                    },
                },
            ]
        }
    }


class GroupingTests(unittest.TestCase):
    @given(st.text(), st.integers(), st.text(), st.dictionaries(st.text(), st.text()))
    def test_irrelevant_fields_do_not_change_group(self, text, line, value, contexts):
        event = exception_event()
        expected = group_key(event)
        event.update(event_id=text, timestamp=text, contexts=contexts)
        entry = event["exception"]["values"][-1]
        entry["value"] = value
        for frame in entry["stacktrace"]["frames"]:
            frame["lineno"] = line
        self.assertEqual(group_key(event), expected)

    @given(st.text().filter(lambda s: s != "Error"))
    def test_exception_type_changes_group(self, value):
        event = exception_event()
        expected = group_key(event)
        event["exception"]["values"][-1]["type"] = value
        self.assertNotEqual(group_key(event), expected)

    @given(st.text().filter(lambda s: s != "app"))
    def test_in_app_module_changes_group(self, value):
        event = exception_event()
        expected = group_key(event)
        event["exception"]["values"][-1]["stacktrace"]["frames"][0]["module"] = value
        self.assertNotEqual(group_key(event), expected)

    @given(st.text().filter(lambda s: s != "run"))
    def test_in_app_function_changes_group(self, value):
        event = exception_event()
        expected = group_key(event)
        event["exception"]["values"][-1]["stacktrace"]["frames"][0]["function"] = value
        self.assertNotEqual(group_key(event), expected)

    def test_fingerprints(self):
        event = {"message": "hello"}
        expected = group_key(event)
        self.assertEqual(expected, digest(["hello"]))
        self.assertEqual(group_key({**event, "fingerprint": ["{{ default }}"]}), expected)
        self.assertEqual(group_key({**event, "fingerprint": []}), expected)
        self.assertEqual(group_key({**event, "fingerprint": ["custom"]}), digest(["custom"]))
        self.assertNotEqual(group_key({**event, "fingerprint": ["custom"]}), expected)
        self.assertEqual(
            group_key({**event, "fingerprint": ["custom", "{{ default }}"]}),
            digest(["custom", "hello"]),
        )

    def test_missing_exception_and_message(self):
        with self.assertRaises(ValueError):
            group_key({})

    def test_message_template_and_fallback(self):
        self.assertEqual(
            group_key({"logentry": {"message": "hello %s"}, "message": "hello Joe"}),
            digest(["hello %s"]),
        )
        self.assertEqual(group_key({"message": "hello"}), digest(["hello"]))

    def test_last_in_app_frame_and_exception_take_precedence(self):
        event = exception_event()
        event["message"] = "ignored"
        frames = event["exception"]["values"][-1]["stacktrace"]["frames"]
        frames.insert(1, {"module": "app.other", "function": "work", "in_app": True})
        self.assertEqual(group_key(event), digest(["Error:app.other:work"]))

    def test_exception_frame_fallbacks(self):
        event = exception_event()
        entry = event["exception"]["values"][-1]
        entry["stacktrace"]["frames"] = [{"filename": "file.py", "function": "go"}]
        self.assertEqual(group_key(event), digest(["Error:file.py:go"]))
        entry["stacktrace"]["frames"] = []
        self.assertEqual(group_key(event), digest(["Error"]))
        del entry["stacktrace"]
        self.assertEqual(group_key(event), digest(["Error"]))
