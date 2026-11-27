"""Summaries of Sentry event data, independent of Sump storage."""

from typing import Any


def summarize_event(event: dict[str, Any]) -> str:
    """Return the most useful short description of an event."""
    values = event.get("exception", {}).get("values", [])
    if values:
        exception = values[-1]
        kind = exception["type"]
        value = exception.get("value")
        return f"{kind}: {value}" if value else kind
    logentry = event.get("logentry", {})
    summary = logentry.get("formatted") or logentry.get("message") or event.get("message")
    if not summary:
        raise ValueError("event has no exception, logentry, or message")
    return summary
