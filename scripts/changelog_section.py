"""Print release notes for a version, or move unreleased entries under a new version.

`changelog_section.py VERSION` prints the notes for VERSION.
`changelog_section.py --release VERSION DATE` rewrites CHANGELOG.md so the
`Unreleased` entries become the VERSION section, unless VERSION already has one.
"""

import re
import sys
from pathlib import Path


def changelog_section(changelog, version):
    lines = changelog.splitlines()
    heading = re.compile(rf"^## \[{re.escape(version)}\](?:\s+-\s+\d{{4}}-\d{{2}}-\d{{2}})?\s*$")
    for index, line in enumerate(lines):
        if heading.fullmatch(line):
            body = []
            for line in lines[index + 1 :]:
                if line.startswith("## "):
                    break
                body.append(line)
            while body and not body[0].strip():
                body.pop(0)
            while body and not body[-1].strip():
                body.pop()
            if not body:
                raise ValueError(f"changelog section for {version} is empty")
            return "\n".join(body)
    raise ValueError(f"changelog has no section for {version}")


UNRELEASED_HEADING = "## [Unreleased]"


def release_changelog(changelog, version, date):
    """Return the changelog with its Unreleased entries filed under VERSION."""
    try:
        changelog_section(changelog, version)
        return changelog
    except ValueError as error:
        if "no section" not in str(error):
            raise
    try:
        entries = changelog_section(changelog, "Unreleased")
    except ValueError as error:
        raise ValueError(
            f"changelog has no section for {version} and no Unreleased entries"
        ) from error
    lines = changelog.splitlines(keepends=True)
    start = lines.index(UNRELEASED_HEADING + "\n")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    section = f"{UNRELEASED_HEADING}\n\n## [{version}] - {date}\n\n{entries}\n"
    rest = "".join(lines[end:])
    return "".join(lines[:start]) + section + ("\n" + rest if rest else "")


def main():
    path = Path("CHANGELOG.md")
    try:
        if len(sys.argv) == 4 and sys.argv[1] == "--release":
            path.write_text(release_changelog(path.read_text(), sys.argv[2], sys.argv[3]))
        elif len(sys.argv) == 2:
            print(changelog_section(path.read_text(), sys.argv[1]))
        else:
            sys.exit("usage: changelog_section.py [--release] VERSION [DATE]")
    except (ValueError, OSError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
