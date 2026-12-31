#!/usr/bin/env python3
"""Create a project from projects/_template.

Usage: python3 scripts/new_project.py <slug> ["Title"]
"""
import datetime
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    slug = sys.argv[1]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("Slug must be lowercase letters, digits and single hyphens, like grid-watch.")
    title = sys.argv[2].strip() if len(sys.argv) == 3 else slug.replace("-", " ").title()
    if not title or '"' in title or "\\" in title or "\n" in title:
        sys.exit("Title must be one line without double quotes or backslashes.")

    dest = ROOT / "projects" / slug
    if dest.exists():
        sys.exit(f"projects/{slug} already exists. Nothing was changed.")

    shutil.copytree(ROOT / "projects" / "_template", dest)
    values = {
        "{{TITLE}}": title,
        "{{DATE}}": datetime.date.today().isoformat(),
    }
    for path in dest.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace(key, value)
        path.write_text(text, encoding="utf-8")

    index = ROOT / "projects" / "index.md"
    text = index.read_text(encoding="utf-8").rstrip("\n")
    gap = "\n" if text.splitlines()[-1].startswith("* ") else "\n\n"
    index.write_text(f"{text}{gap}* [{title}]({slug}/AGENTS.md)\n", encoding="utf-8")

    print(f"Created projects/{slug}")
    print(f"Next: fill in projects/{slug}/kb/spec.md")


if __name__ == "__main__":
    main()
