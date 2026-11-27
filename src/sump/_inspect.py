"""Read-only inspection of project occurrences."""

from pathlib import Path
from typing import Any

from sump._claims import SCHEMA_VERSION, _parse_occurrence_filename, _read_occurrence
from sump._events import summarize_event
from sump._registry import ProjectRegistry, RegistryCorruptionError
from sump._sdk import validate_project

LIST_LIMIT = 20


def _occurrence_paths(registry: ProjectRegistry) -> list[tuple[Path, str]]:
    paths = registry.paths
    return (
        [(path, "pending") for path in paths.pending.glob("*.envelope")]
        + [(path, "claimed") for path in paths.claimed.glob("*/*.envelope")]
        + [(path, "acknowledged") for path in paths.acknowledged.glob("*/*.envelope")]
    )


def list_project(project: str) -> dict[str, Any]:
    """List recent occurrences without changing their state."""
    validate_project(project)
    registry = ProjectRegistry.from_environment(project)
    with registry.claim_lock():
        paths = sorted(
            _occurrence_paths(registry),
            key=lambda item: _parse_occurrence_filename(item[0]),
            reverse=True,
        )
        occurrences = []
        for path, state in paths[:LIST_LIMIT]:
            record = _read_occurrence(path)
            occurrences.append(
                {
                    "occurrence_id": record["occurrence_id"],
                    "captured_at": record["captured_at"],
                    "state": state,
                    "summary": summarize_event(record["event"]),
                }
            )
    return {"schema_version": SCHEMA_VERSION, "project": project, "occurrences": occurrences}


def show_occurrence(project: str, occurrence_id: str) -> dict[str, Any]:
    """Show one occurrence without changing its state."""
    validate_project(project)
    registry = ProjectRegistry.from_environment(project)
    with registry.claim_lock():
        matches = [
            (path, state)
            for path, state in _occurrence_paths(registry)
            if _parse_occurrence_filename(path)[1] == occurrence_id
        ]
        if not matches:
            raise FileNotFoundError(f"occurrence not found: {occurrence_id}")
        if len(matches) > 1:
            raise RegistryCorruptionError(f"duplicate occurrence ID: {occurrence_id}")
        path, state = matches[0]
        record = _read_occurrence(path)
    return {"schema_version": SCHEMA_VERSION, "project": project, "state": state, **record}
