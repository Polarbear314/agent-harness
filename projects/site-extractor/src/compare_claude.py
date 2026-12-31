#!/usr/bin/env python3
"""Run the extractor with Claude instead of the local model, to compare the two.

Usage: python3 src/compare_claude.py <article folder> <output folder> [--skip holdout.txt]

Uses the same prompt, rules, reply format and script checks as extract.py. This sends the
article text to Anthropic. Claude runs through "claude -p" in an empty temporary folder with
no tools, memory or project files. Claude Code still adds a few details of its own, such as
the date, the folder's path and the account's email.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import extract  # noqa: E402

MODEL = "claude-opus-5-6"


def ask_claude(system, text):
    """Return Claude's reply as text. The user message is the same one Ollama gets."""
    command = ["claude", "-p", "--model", MODEL, "--system-prompt", system,
               "--json-schema", json.dumps(extract.SCHEMA), "--output-format", "json",
               "--tools", "", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"]
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input="The article:\n\n" + text, cwd=empty,
                              capture_output=True, text=True, timeout=600)
    try:
        reply = json.loads(done.stdout)
    except ValueError:
        raise ValueError(f"claude gave no JSON: {(done.stderr or done.stdout)[:300]}") from None
    if done.returncode or reply.get("is_error"):
        raise ValueError(f"claude failed: {str(reply.get('result'))[:300]}")
    used = sorted(reply.get("modelUsage", {}))
    if not any(name.startswith(MODEL) for name in used):
        raise ValueError(f"expected {MODEL}, but claude used {used}")
    return json.dumps(reply["structured_output"])


if __name__ == "__main__":
    extract.MODEL = MODEL  # recorded in raw/<article>.json
    extract.run.__defaults__ = (ask_claude,)
    extract.main()
