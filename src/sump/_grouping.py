import hashlib
import json
from typing import Any


def _default_group(event: dict[str, Any]) -> str:
    values = (event.get("exception") or {}).get("values") or []
    if values:
        exception = values[-1]
        frames = (exception.get("stacktrace") or {}).get("frames") or []
        if not frames:
            return exception["type"]
        frame = next((frame for frame in reversed(frames) if frame.get("in_app")), frames[-1])
        module = frame.get("module") or frame.get("filename", "")
        return f"{exception['type']}:{module}:{frame.get('function', '')}"

    message = (event.get("logentry") or {}).get("message")
    if message is None:
        message = event.get("message")
    if message is None:
        raise ValueError("Event has neither an exception nor a message")
    return message


def group_key(event: dict[str, Any]) -> str:
    default = _default_group(event)
    fingerprint = event.get("fingerprint")
    parts = fingerprint if isinstance(fingerprint, list) and fingerprint else [default]
    parts = [default if part == "{{ default }}" else part for part in parts]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()
