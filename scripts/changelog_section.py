"""Print release notes for a version, or move unreleased entries under a new version.

`changelog_section.py VERSION` prints the notes for VERSION.
`changelog_section.py --release VERSION DATE` rewrites CHANGELOG.md so the
`Unreleased` entries become the VERSION section, unless VERSION already has one.
`changelog_section.py --next CURRENT` prints the version the `Unreleased`
entries call for.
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


# Keep a Changelog section headings, by the semantic version part they bump.
MINOR_HEADINGS = {"Added", "Changed", "Deprecated", "Removed"}
PATCH_HEADINGS = {"Fixed", "Security"}
RELEASED_VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")


def next_version(current, changelog):
    """Return the version after CURRENT that the Unreleased entries call for.

    Removed entries bump the major version from 1.0.0 on; before 1.0.0 every
    incompatible change bumps the minor version.
    """
    match = RELEASED_VERSION.fullmatch(current)
    if not match:
        raise ValueError(f"cannot bump {current}; give the version to release")
    major, minor, patch = (int(part) for part in match.groups())
    try:
        entries = changelog_section(changelog, "Unreleased")
    except ValueError as error:
        raise ValueError("nothing to release: the Unreleased section has no entries") from error
    headings = set()
    for line in entries.splitlines():
        if line.startswith("### "):
            heading = line[4:].strip()
            if heading not in MINOR_HEADINGS | PATCH_HEADINGS:
                raise ValueError(f"unknown changelog heading in Unreleased: {heading}")
            headings.add(heading)
        elif line.strip() and not headings:
            raise ValueError("Unreleased entries must sit under a ### heading such as Added")
    if major >= 1 and "Removed" in headings:
        return f"{major + 1}.0.0"
    if headings & MINOR_HEADINGS:
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def main():
    path = Path("CHANGELOG.md")
    try:
        if len(sys.argv) == 4 and sys.argv[1] == "--release":
            path.write_text(release_changelog(path.read_text(), sys.argv[2], sys.argv[3]))
        elif len(sys.argv) == 3 and sys.argv[1] == "--next":
            print(next_version(sys.argv[2], path.read_text()))
        elif len(sys.argv) == 2:
            print(changelog_section(path.read_text(), sys.argv[1]))
        else:
            sys.exit("usage: changelog_section.py [--release | --next] VERSION [DATE]")
    except (ValueError, OSError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
