"""Durable filesystem storage for captured Sentry envelopes."""

import fcntl
import json
import os
import shlex
import subprocess
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from platformdirs import user_state_path
from sentry_sdk.envelope import Envelope

from sump._events import summarize_event
from sump._grouping import group_key

STATE_DIRECTORY_ENVIRONMENT_VARIABLE = "SUMP_STATE_DIR"
DIRECTORY_MODE = 0o700
FILE_MODE = 0o600
NOTIFY_TIMEOUT_SECONDS = 10
NOTIFY_COMMAND_ENVIRONMENT_VARIABLE = "SUMP_NOTIFY_COMMAND"


class RegistryCorruptionError(ValueError):
    """The on-disk registry violates Sump's state invariants."""


@dataclass(frozen=True)
class ProjectPaths:
    """Filesystem locations used by one project registry."""

    root: Path
    temporary: Path
    projects: Path
    project: Path
    lock: Path
    pending: Path
    staging: Path
    claimed: Path
    acknowledged: Path
    expired: Path
    notified: Path


def resolve_state_root() -> Path:
    """Resolve the central state root without creating it."""
    configured_root = os.environ.get(STATE_DIRECTORY_ENVIRONMENT_VARIABLE)
    if configured_root is None:
        return user_state_path("sump", appauthor=False)
    if configured_root == "":
        raise ValueError(f"{STATE_DIRECTORY_ENVIRONMENT_VARIABLE} must not be empty")

    root = Path(configured_root).expanduser()
    if not root.is_absolute():
        raise ValueError(f"{STATE_DIRECTORY_ENVIRONMENT_VARIABLE} must be an absolute path")
    return root


def project_paths(root: Path, project: str) -> ProjectPaths:
    """Return all storage paths used to capture events for a project."""
    projects_directory = root / "projects"
    project_directory = projects_directory / project
    return ProjectPaths(
        root=root,
        temporary=root / "tmp",
        projects=projects_directory,
        project=project_directory,
        lock=project_directory / "project.lock",
        pending=project_directory / "pending",
        staging=project_directory / "staging",
        claimed=project_directory / "claimed",
        acknowledged=project_directory / "acknowledged",
        expired=project_directory / "expired",
        notified=project_directory / "notified",
    )


def _ensure_private_directory(path: Path) -> None:
    path.mkdir(mode=DIRECTORY_MODE, parents=True, exist_ok=True)
    path.chmod(DIRECTORY_MODE)


def _fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _occurrence_filename() -> str:
    captured_at = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    return f"{captured_at}-{uuid.uuid4().hex}.envelope"


class ProjectRegistry:
    """Store complete event envelopes for one project."""

    def __init__(self, paths: ProjectPaths) -> None:
        self.paths = paths

    @classmethod
    def from_environment(cls, project: str) -> "ProjectRegistry":
        """Create a project registry from the central state configuration."""
        return cls(project_paths(resolve_state_root(), project))

    @contextmanager
    def claim_lock(self) -> Iterator[None]:
        """Hold the advisory lock that serializes project collection operations."""
        for directory in (self.paths.root, self.paths.projects, self.paths.project):
            _ensure_private_directory(directory)

        descriptor = os.open(
            self.paths.lock,
            os.O_RDWR | os.O_CREAT,
            FILE_MODE,
        )
        try:
            os.fchmod(descriptor, FILE_MODE)
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
            os.close(descriptor)

    def store(self, envelope: Envelope) -> Path | None:
        """Store an event envelope durably, or ignore a non-event envelope."""
        event = envelope.get_event()
        if event is None:
            return None

        self._ensure_directories()
        filename = _occurrence_filename()
        temporary_path = self.paths.temporary / f"{filename}.tmp"
        pending_path = self.paths.pending / filename

        descriptor = os.open(
            temporary_path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            FILE_MODE,
        )
        with os.fdopen(descriptor, "wb") as temporary_file:
            envelope.serialize_into(temporary_file)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, pending_path)
        _fsync_directory(self.paths.pending)
        self._notify(event, filename)
        return pending_path

    def _notify(self, event: dict, filename: str) -> None:
        command = os.environ.get(NOTIFY_COMMAND_ENVIRONMENT_VARIABLE)
        if command is None:
            return
        if not command.strip():
            raise ValueError(f"{NOTIFY_COMMAND_ENVIRONMENT_VARIABLE} must not be empty")
        argv = shlex.split(command)
        if not argv:
            raise ValueError(f"{NOTIFY_COMMAND_ENVIRONMENT_VARIABLE} must not be empty")
        key = group_key(event)
        summary = summarize_event(event)
        _ensure_private_directory(self.paths.notified)
        marker = self.paths.notified / key
        try:
            descriptor = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, FILE_MODE)
        except FileExistsError:
            return
        os.close(descriptor)
        timestamp, occurrence_id = filename.removesuffix(".envelope").rsplit("-", 1)
        captured_at = (
            datetime.strptime(timestamp, "%Y%m%dT%H%M%S.%fZ")
            .replace(tzinfo=timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        )
        payload = {
            "schema_version": 1,
            "project": self.paths.project.name,
            "group_key": key,
            "occurrence_id": occurrence_id,
            "captured_at": captured_at,
            "summary": summary,
        }
        try:
            subprocess.run(
                argv,
                input=json.dumps(payload),
                text=True,
                check=True,
                timeout=NOTIFY_TIMEOUT_SECONDS,
            )
        except Exception:
            marker.unlink(missing_ok=True)
            raise

    def _ensure_directories(self) -> None:
        for directory in (
            self.paths.root,
            self.paths.temporary,
            self.paths.projects,
            self.paths.project,
            self.paths.pending,
        ):
            _ensure_private_directory(directory)
