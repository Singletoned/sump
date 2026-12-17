"""Print release notes for a version from the current changelog."""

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


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: changelog_section.py VERSION")
    try:
        print(changelog_section(Path("CHANGELOG.md").read_text(), sys.argv[1]))
    except (ValueError, OSError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
