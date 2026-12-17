"""Properties of changelog section extraction."""

import unittest

from hypothesis import given
from hypothesis import strategies as st

from scripts.changelog_section import changelog_section, release_changelog

RELEASE_DATE = "2026-12-17"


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

    @given(
        st.lists(
            st.text(alphabet=st.characters(blacklist_categories=("Cs", "Cc", "Zl", "Zp"))).filter(
                lambda line: not line.startswith("## ") and line.strip()
            ),
            min_size=1,
            max_size=5,
        )
    )
    def test_release_moves_unreleased_entries_under_the_version(self, entries):
        older = "## [1.0.0] - 2026-01-01\n\n- Old\n"
        changelog = "# Changelog\n\n## [Unreleased]\n\n" + "\n".join(entries) + "\n\n" + older
        released = release_changelog(changelog, "1.1.0", RELEASE_DATE)
        self.assertIn(f"## [1.1.0] - {RELEASE_DATE}\n", released)
        self.assertEqual(changelog_section(released, "1.1.0"), "\n".join(entries))
        self.assertTrue(released.startswith("# Changelog\n\n## [Unreleased]\n\n## [1.1.0]"))
        self.assertTrue(released.endswith(older))

    def test_release_keeps_an_existing_version_section(self):
        changelog = "# Changelog\n\n## [Unreleased]\n\n- New\n\n## [1.0.0] - 2026-01-01\n\n- Old\n"
        self.assertEqual(release_changelog(changelog, "1.0.0", RELEASE_DATE), changelog)

    def test_release_rejects_empty_unreleased_entries(self):
        for changelog in ("# Changelog\n\n## [Unreleased]\n\n", "# Changelog\n"):
            with (
                self.subTest(changelog=changelog),
                self.assertRaisesRegex(ValueError, "no section"),
            ):
                release_changelog(changelog, "1.1.0", RELEASE_DATE)
