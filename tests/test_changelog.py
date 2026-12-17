"""Properties of changelog section extraction."""

import unittest

from hypothesis import given
from hypothesis import strategies as st

from scripts.changelog_section import changelog_section


class ChangelogTests(unittest.TestCase):
    @given(
        st.lists(
            st.lists(
                st.text(
                    alphabet=st.characters(blacklist_categories=("Cs", "Cc", "Zl", "Zp"))
                ).filter(lambda line: not line.startswith("## ")),
                min_size=1,
                max_size=5,
            ).filter(lambda lines: any(line.strip() for line in lines)),
            min_size=2,
            max_size=5,
        )
    )
    def test_extracts_each_generated_section(self, bodies):
        sections = [
            f"## [1.0.{i}] - 2026-01-01\n\n" + "\n".join(body) + "\n\n"
            for i, body in enumerate(bodies)
        ]
        changelog = "# Changelog\n\n" + "".join(sections) + "## [9.9.9]\n \n"
        for i, body in enumerate(bodies):
            while body and not body[0].strip():
                body = body[1:]
            while body and not body[-1].strip():
                body = body[:-1]
            self.assertEqual(changelog_section(changelog, f"1.0.{i}"), "\n".join(body))
        with self.assertRaisesRegex(ValueError, "no section"):
            changelog_section(changelog, "8.8.8")
        with self.assertRaisesRegex(ValueError, "empty"):
            changelog_section(changelog, "9.9.9")
