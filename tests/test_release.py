"""Tests for the transactional release command."""

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RELEASE_SCRIPT = PROJECT_ROOT / "scripts" / "release.sh"


class ReleaseCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name)
        self.repository = self.root / "repository"
        self.remote = self.root / "remote.git"
        self.bin_directory = self.root / "bin"
        self.command_log = self.root / "commands.log"

        self._run(["git", "init", "--bare", "--initial-branch=main", self.remote])
        self._run(["git", "init", "--initial-branch=main", self.repository])
        self._git("config", "user.name", "Release Test")
        self._git("config", "user.email", "release@example.com")
        self._git("remote", "add", "origin", str(self.remote))
        (self.repository / "pyproject.toml").write_text(
            '[project]\nname = "sump"\nversion = "0.1.0"\n'
        )
        (self.repository / "uv.lock").write_text('version = "0.1.0"\n')
        (self.repository / "CHANGELOG.md").write_text(
            "".join(
                f"## [{version}] - 2026-01-01\n\n- Notes\n\n"
                for version in ("0.1.0", "0.2.0", "0.2.0a1", "0.2.0b2", "0.2.0rc3")
            )
        )
        self._git("add", "pyproject.toml", "uv.lock", "CHANGELOG.md")
        self._git("commit", "-m", "Initial release state")
        self._git("push", "-u", "origin", "main")
        self.initial_commit = self._git_output("rev-parse", "HEAD")
        self._create_fake_commands()

    def test_release_versions_commits_tags_verifies_and_atomically_pushes(self) -> None:
        completed = self._release("0.2.0")

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn('version = "0.2.0"', (self.repository / "pyproject.toml").read_text())
        self.assertEqual(self._git_output("log", "-1", "--format=%s"), "Release v0.2.0")
        self.assertEqual(self._git_output("tag", "--list", "v0.2.0"), "v0.2.0")
        release_commit = self._git_output("rev-parse", "HEAD")
        self.assertEqual(self._remote_output("rev-parse", "refs/heads/main"), release_commit)
        self.assertEqual(self._remote_output("rev-parse", "refs/tags/v0.2.0^{}"), release_commit)
        self.assertEqual(self.command_log.read_text().splitlines(), ["compatibility", "smoke"])
        self.assertEqual(self._git_output("status", "--porcelain"), "")

    def test_release_accepts_prerelease_versions(self) -> None:
        for version in ("0.2.0a1", "0.2.0b2", "0.2.0rc3"):
            with self.subTest(version=version), self._fresh_repository():
                completed = self._release(version)
                self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_release_can_publish_the_current_untagged_version(self) -> None:
        completed = self._release("0.1.0")

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(self._git_output("log", "-1", "--format=%s"), "Release v0.1.0")
        self.assertEqual(self._git_output("tag", "--list", "v0.1.0"), "v0.1.0")
        release_commit = self._git_output("rev-parse", "HEAD")
        self.assertNotEqual(release_commit, self.initial_commit)
        self.assertEqual(self._remote_output("rev-parse", "refs/heads/main"), release_commit)
        self.assertEqual(self._remote_output("rev-parse", "refs/tags/v0.1.0^{}"), release_commit)

    def test_release_rejects_missing_changelog_before_mutation(self) -> None:
        completed = self._release("0.3.0")

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("no section", completed.stderr)
        self.assertEqual(self._git_output("rev-parse", "HEAD"), self.initial_commit)
        self.assertEqual(self._git_output("status", "--porcelain"), "")
        self.assertEqual(self._git_output("tag", "--list"), "")
        self.assertEqual(self._remote_output("rev-parse", "refs/heads/main"), self.initial_commit)
        self.assertEqual(self._remote_output("tag", "--list"), "")
        self.assertFalse(self.command_log.exists())

    def test_release_rejects_invalid_versions_before_mutation(self) -> None:
        for version in ("next", "0.2", "0.2.0.post1"):
            with self.subTest(version=version):
                completed = self._release(version)
                self.assertNotEqual(completed.returncode, 0)
                self.assertEqual(self._git_output("rev-parse", "HEAD"), self.initial_commit)
                self.assertEqual(self._git_output("status", "--porcelain"), "")
        self.assertFalse(self.command_log.exists())

    def test_failed_verification_rolls_back_version_commit_and_tag(self) -> None:
        completed = self._release("0.2.0", fail_target="smoke")

        self.assertNotEqual(completed.returncode, 0)
        self._assert_release_was_rolled_back()
        self.assertIn('version = "0.1.0"', (self.repository / "pyproject.toml").read_text())

    def test_failed_atomic_push_rolls_back_the_local_release(self) -> None:
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)

        completed = self._release("0.2.0")

        self.assertNotEqual(completed.returncode, 0)
        self._assert_release_was_rolled_back()

    def test_release_rejects_a_tag_that_already_exists_on_origin(self) -> None:
        self._git("tag", "--annotate", "v0.2.0", "--message", "Existing tag")
        self._git("push", "origin", "v0.2.0")
        self._git("tag", "--delete", "v0.2.0")

        completed = self._release("0.2.0")

        self.assertNotEqual(completed.returncode, 0)
        self.assertIn("tag v0.2.0 already exists on origin", completed.stderr)
        self.assertEqual(self._git_output("rev-parse", "HEAD"), self.initial_commit)
        self.assertEqual(self._git_output("tag", "--list", "v0.2.0"), "")
        self.assertFalse(self.command_log.exists())

    def test_release_rejects_a_dirty_or_diverged_main_branch(self) -> None:
        (self.repository / "pyproject.toml").write_text('version = "dirty"\n')
        dirty = self._release("0.2.0")
        self.assertNotEqual(dirty.returncode, 0)
        self.assertIn("working tree must be clean", dirty.stderr)

        self._git("restore", "pyproject.toml")
        self._git("checkout", "-b", "diverged")
        (self.repository / "remote-change.txt").write_text("remote\n")
        self._git("add", "remote-change.txt")
        self._git("commit", "-m", "Remote change")
        self._git("push", "origin", "diverged:main")
        self._git("checkout", "main")
        (self.repository / "local-change.txt").write_text("local\n")
        self._git("add", "local-change.txt")
        self._git("commit", "-m", "Local change")
        diverged = self._release("0.2.0")
        self.assertNotEqual(diverged.returncode, 0)
        self.assertIn("main must contain origin/main", diverged.stderr)

    def test_release_pushes_local_commits_ahead_of_origin(self) -> None:
        (self.repository / "local-change.txt").write_text("ahead\n")
        self._git("add", "local-change.txt")
        self._git("commit", "-m", "Local change")
        local_commit = self._git_output("rev-parse", "HEAD")

        completed = self._release("0.2.0")

        self.assertEqual(completed.returncode, 0, completed.stderr)
        release_commit = self._git_output("rev-parse", "HEAD")
        self.assertEqual(self._git_output("rev-parse", "HEAD^"), local_commit)
        self.assertEqual(self._remote_output("rev-parse", "refs/heads/main"), release_commit)

    def test_release_without_a_version_bumps_from_the_unreleased_entries(self) -> None:
        changelog = self.repository / "CHANGELOG.md"
        changelog.write_text(
            "# Changelog\n\n## [Unreleased]\n\n### Fixed\n\n- A fix\n\n" + changelog.read_text()
        )
        self._git("commit", "-am", "Add unreleased fix")
        self._git("push", "origin", "main")

        completed = self._release(None)

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("release: releasing 0.1.1", completed.stdout)
        self.assertEqual(self._git_output("tag", "--list", "v*"), "v0.1.1")
        self.assertIn('version = "0.1.1"', (self.repository / "pyproject.toml").read_text())

    def test_release_moves_unreleased_entries_into_the_release_commit(self) -> None:
        changelog = self.repository / "CHANGELOG.md"
        changelog.write_text(
            "# Changelog\n\n## [Unreleased]\n\n- New thing\n\n" + changelog.read_text()
        )
        self._git("commit", "-am", "Add unreleased entry")
        self._git("push", "origin", "main")

        completed = self._release("0.3.0")

        self.assertEqual(completed.returncode, 0, completed.stderr)
        released = self._git_output("show", "v0.3.0:CHANGELOG.md")
        self.assertRegex(
            released, r"## \[Unreleased\]\n\n## \[0\.3\.0\] - \d{4}-\d{2}-\d{2}\n\n- New thing\n"
        )
        self.assertEqual(self._git_output("status", "--porcelain"), "")

    def _fresh_repository(self):
        test_case = self

        class FreshRepository:
            def __enter__(self) -> None:
                return None

            def __exit__(self, *args: object) -> None:
                test_case._git("reset", "--hard", test_case.initial_commit)
                for tag in test_case._git_output("tag", "--list", "v*").splitlines():
                    test_case._git("tag", "--delete", tag)
                test_case._run(
                    [
                        "git",
                        "--git-dir",
                        str(test_case.remote),
                        "update-ref",
                        "refs/heads/main",
                        test_case.initial_commit,
                    ]
                )
                for reference in test_case._remote_output(
                    "for-each-ref", "--format=%(refname)", "refs/tags"
                ).splitlines():
                    test_case._run(
                        ["git", "--git-dir", str(test_case.remote), "update-ref", "-d", reference]
                    )
                test_case.command_log.unlink(missing_ok=True)

        return FreshRepository()

    def _assert_release_was_rolled_back(self) -> None:
        self.assertEqual(self._git_output("rev-parse", "HEAD"), self.initial_commit)
        self.assertEqual(self._git_output("tag", "--list", "v0.2.0"), "")
        self.assertEqual(self._remote_output("rev-parse", "refs/heads/main"), self.initial_commit)
        self.assertEqual(self._git_output("status", "--porcelain"), "")

    def _create_fake_commands(self) -> None:
        self.bin_directory.mkdir()
        uv = self.bin_directory / "uv"
        uv.write_text(
            """#!/bin/sh
set -eu
if [ "$1" != "version" ]; then
    echo "unexpected uv command: $*" >&2
    exit 2
fi
if [ "${2:-}" = "--short" ]; then
    python3 <<'PY'
import pathlib
import re
text = pathlib.Path("pyproject.toml").read_text()
print(re.search(r'version = "([^"]+)', text).group(1))
PY
    exit 0
fi
python3 - "$2" <<'PY'
import pathlib
import re
import sys
version = sys.argv[1]
for filename in ("pyproject.toml", "uv.lock"):
    path = pathlib.Path(filename)
    path.write_text(re.sub(r'version = "[^"]+"', f'version = "{version}"', path.read_text()))
PY
"""
        )
        make = self.bin_directory / "make"
        make.write_text(
            """#!/bin/sh
set -eu
printf '%s\n' "$1" >> "$RELEASE_TEST_LOG"
if [ "${RELEASE_TEST_FAIL_TARGET:-}" = "$1" ]; then
    echo "injected $1 failure" >&2
    exit 42
fi
"""
        )
        executable = stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR
        uv.chmod(executable)
        make.chmod(executable)

    def _release(
        self, version: str | None, fail_target: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment["PATH"] = f"{self.bin_directory}{os.pathsep}{environment['PATH']}"
        environment["RELEASE_TEST_LOG"] = str(self.command_log)
        if fail_target is not None:
            environment["RELEASE_TEST_FAIL_TARGET"] = fail_target
        return subprocess.run(
            [RELEASE_SCRIPT] if version is None else [RELEASE_SCRIPT, version],
            cwd=self.repository,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

    def _git(self, *arguments: str) -> None:
        self._run(["git", *arguments], cwd=self.repository)

    def _git_output(self, *arguments: str) -> str:
        return self._output(["git", *arguments], cwd=self.repository)

    def _remote_output(self, *arguments: str) -> str:
        return self._output(["git", "--git-dir", str(self.remote), *arguments])

    def _run(self, command: list[object], cwd: Path | None = None) -> None:
        subprocess.run([str(part) for part in command], cwd=cwd, check=True, capture_output=True)

    def _output(self, command: list[object], cwd: Path | None = None) -> str:
        return subprocess.check_output([str(part) for part in command], cwd=cwd, text=True).strip()


if __name__ == "__main__":
    unittest.main()
