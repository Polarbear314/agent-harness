#!/usr/bin/env python3
"""Claude Code Stop hook. When Claude finishes a turn with uncommitted changes in a
project's src/ but none in its kb/, send it back once to update the kb."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    if event.get("stop_hook_active"):
        return  # already sent back once, so do not loop
    result = subprocess.run(
        ["git", "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames"],
        cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        return  # not a git repo yet
    code, docs = set(), set()
    for entry in result.stdout.split("\0"):
        parts = entry[3:].split("/")
        if len(parts) > 3 and parts[0] == "projects" and parts[1] != "_template":
            if parts[2] == "src":
                code.add(parts[1])
            elif parts[2] == "kb":
                docs.add(parts[1])
    stale = sorted(code - docs)
    if stale:
        print(f"src/ changed but kb/ did not in: {', '.join(stale)}. Update kb/tasks.md and "
              "kb/handoff.md to match. If nothing there needs to change, say why and finish.",
              file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
