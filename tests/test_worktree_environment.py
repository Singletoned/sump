import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class WorktreeEnvironmentTests(unittest.TestCase):
    def test_make_uses_each_worktrees_environment(self) -> None:
        makefile = Path(__file__).resolve().parents[1] / "Makefile"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            bin_dir = root / "bin"
            bin_dir.mkdir()
            uv = bin_dir / "uv"
            uv.write_text(
                '#!/bin/sh\nprintf "%s\\n%s\\n" "$UV_PROJECT_ENVIRONMENT" '
                '"$VIRTUAL_ENV" >> "$ENVIRONMENT_LOG"\n'
            )
            uv.chmod(0o755)
            env = os.environ | {
                "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
                "UV_PROJECT_ENVIRONMENT": str(root / "shared"),
                "VIRTUAL_ENV": str(root / "shared"),
            }
            for name in ("first checkout", "second checkout"):
                checkout = root / name
                checkout.mkdir()
                shutil.copy(makefile, checkout / "Makefile")
                log = checkout / "environment.log"
                subprocess.run(
                    ["make", "setup", "check"],
                    cwd=checkout,
                    env=env | {"ENVIRONMENT_LOG": str(log)},
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(log.read_text().splitlines(), [str(checkout / ".venv")] * 8)
