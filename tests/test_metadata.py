import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProjectSummaryTests(unittest.TestCase):
    def test_readme_starts_with_valid_project_description(self):
        metadata = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        match = re.search(r'^description\s*=\s*"([^"\n]+)"\s*$', metadata, re.MULTILINE)
        self.assertIsNotNone(match, "project description not found")
        description = match.group(1)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        opening = re.search(r"\A# sump\s*\n\s*(?:\[!\[[^\n]+\n\s*)?([^\n]+)", readme, re.IGNORECASE)
        self.assertIsNotNone(opening, "README opening paragraph not found")
        self.assertTrue(opening.group(1).startswith(description))
        self.assertTrue(description.endswith("."))
        self.assertEqual(description.count("."), 1)
        self.assertLess(len(description), 120)
        self.assertFalse(description.lower().startswith("sump"))
