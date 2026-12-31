#!/usr/bin/env python3
"""Print the next open task in a project.

Usage: python3 scripts/next_task.py <slug> [local|cloud]

Tasks run in order. If the next open task is for the other model, this says so
instead of skipping ahead. It also prints the pages the task names, so a small
model does not have to remember to open them.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["Model", "Status", "Files", "Do", "Check"]
ALLOWED = {"Model": {"local", "cloud"}, "Status": {"open", "done"}}


def parse(text):
    """Return [(heading, fields, body)] for each task, ignoring code blocks."""
    text = re.sub(r"^```.*?^```\s*$", "", text, flags=re.S | re.M)
    tasks = []
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        heading, _, body = part.partition("\n")
        fields = {k: v.strip() for k, v in re.findall(r"^([A-Z][a-z]+):[ \t]*(.*)$", body, re.M)}
        tasks.append((heading.strip(), fields, body.strip()))
    return tasks


def problems(text):
    found = []
    for heading, fields, _ in parse(text):
        for name in REQUIRED:
            if not fields.get(name):
                found.append(f"task '{heading}' has no {name}")
            elif name in ALLOWED and fields[name] not in ALLOWED[name]:
                found.append(f"task '{heading}': {name} must be {' or '.join(sorted(ALLOWED[name]))}")
        for name in pages(fields):
            path = (ROOT / name).resolve()
            if ROOT not in path.parents or not path.is_file():
                found.append(f"task '{heading}': no such page: {name}")
    return found


def pages(fields):
    """Optional Pages: field. Paths from the repo root, separated by commas."""
    return [p.strip() for p in fields.get("Pages", "").split(",") if p.strip()]


def main():
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in ALLOWED["Model"]):
        sys.exit(__doc__)
    path = ROOT / "projects" / sys.argv[1] / "kb" / "tasks.md"
    if not path.is_file():
        sys.exit(f"No such file: {path.relative_to(ROOT)}")
    text = path.read_text(encoding="utf-8")
    if problems(text):
        sys.exit("Fix kb/tasks.md first:\n" + "\n".join(problems(text)))
    for heading, fields, body in parse(text):
        if fields["Status"] == "done":
            continue
        if len(sys.argv) == 3 and fields["Model"] != sys.argv[2]:
            print(f"Stop. The next task, '{heading}', is for the {fields['Model']} model.")
            return
        print(f"## {heading}\n{body}\n\nPaths are inside projects/{sys.argv[1]}/. Do only this task.")
        for name in pages(fields):
            print(f"\n--- {name} (already open for you) ---\n{(ROOT / name).read_text(encoding='utf-8')}")
        return
    print("No open tasks.")


if __name__ == "__main__":
    main()
