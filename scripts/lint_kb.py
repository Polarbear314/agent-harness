#!/usr/bin/env python3
"""Check every knowledge base in the repo.

Usage: python3 scripts/lint_kb.py [--staged]

Errors (exit 1): missing or broken frontmatter, broken links, pages no index links
to, and rule files too long for a small model.
Warnings: long pages, and TODOs that are still open.

--staged also fails when a commit changes a project's src/ but nothing in its kb/.
"""
import re
import subprocess
import sys
from pathlib import Path

from next_task import problems

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["type", "title", "description", "tags", "timestamp"]
TYPES = {"Concept", "Policy", "Playbook", "Reference", "Lesson", "Decision"}
PAGE_CHARS = 4000    # about 1,000 tokens
RULES_CHARS = 6000   # about 1,500 tokens, loaded in every session
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
SKIP = {".git", "node_modules", ".venv", "_template"}

errors, warnings = [], []


def rel(path):
    return path.relative_to(ROOT).as_posix()


def strip_code(text):
    text = re.sub(r"^\s*(```|~~~).*?^\s*\1\s*$", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def frontmatter(text):
    """Return a dict, None if absent, or a string describing the problem."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 3)
    if end == -1:
        return "frontmatter never closes"
    data = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "-", "#")):
            continue
        key, colon, value = line.partition(":")
        if not colon:
            return f"cannot read frontmatter line: {line}"
        if key in data:
            return f"duplicate frontmatter field: {key}"
        data[key.strip()] = value.strip().strip("\"'")
    return data


def links(path, text):
    """Yield local files this page links to, and report the broken ones."""
    for target in LINK.findall(strip_code(text)):
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
            continue
        found = (path.parent / target.split("#")[0]).resolve()
        if not found.exists():
            errors.append(f"{rel(path)}: broken link to {target}")
        else:
            yield found


def catalog_problems(*args):
    import library  # imported here because library.py also imports this file
    return library.catalog_problems(*args)


def load_vocabulary():
    import library
    return library.load_vocabulary()


def check_bundle(kb, terms, variants):
    pages = sorted(p for p in kb.rglob("*.md"))
    top = kb / "index.md"
    if not top.exists():
        errors.append(f"{rel(kb)}: no index.md")
        return
    graph = {}
    for page in pages:
        text = page.read_text(encoding="utf-8")
        graph[page.resolve()] = set(links(page, text))
        meta = frontmatter(text)
        if isinstance(meta, str):
            errors.append(f"{rel(page)}: {meta}")
            continue
        if page == top:
            if not meta or not meta.get("okf_version"):
                errors.append(f"{rel(page)}: needs okf_version in its frontmatter")
        elif page.name in ("index.md", "log.md"):
            if meta is not None:
                errors.append(f"{rel(page)}: this file should have no frontmatter")
        elif meta is None:
            errors.append(f"{rel(page)}: no frontmatter")
        else:
            for field in FIELDS:
                if not meta.get(field):
                    errors.append(f"{rel(page)}: missing {field}")
            if meta.get("type") and meta["type"] not in TYPES:
                errors.append(f"{rel(page)}: unknown type {meta['type']}")
            wrong, unsure = catalog_problems(kb, page, meta, terms, variants)
            errors.extend(f"{rel(page)}: {w}" for w in wrong)
            warnings.extend(f"{rel(page)}: {w}" for w in unsure)
            stamp = meta.get("timestamp", "")
            if stamp and not re.fullmatch(r"\d{4}-\d\d-\d\d", stamp):
                errors.append(f"{rel(page)}: timestamp must be YYYY-MM-DD")
        if page.name == "tasks.md" and page.parent == kb:
            errors.extend(f"{rel(page)}: {p}" for p in problems(text))
        if len(text) > PAGE_CHARS and page.name not in ("log.md", "tasks.md"):
            warnings.append(f"{rel(page)}: about {len(text) // 4} tokens, consider splitting")
        todos = len(re.findall(r"\bTODO\b", strip_code(text)))
        if todos:
            warnings.append(f"{rel(page)}: {todos} TODO")

    # A page is findable only if you can reach it from the top index through indexes.
    seen, queue = set(), [top.resolve()]
    while queue:
        page = queue.pop()
        if page in seen:
            continue
        seen.add(page)
        if page.name == "index.md":
            queue.extend(graph.get(page, ()))
    for page in pages:
        if page.resolve() not in seen:
            errors.append(f"{rel(page)}: no index links to it, so agents will not find it")


def check_staged():
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "-z"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout
    code, docs = set(), set()
    for name in out.split("\0"):
        parts = name.split("/")
        if len(parts) > 3 and parts[0] == "projects" and parts[1] != "_template":
            if parts[2] == "src":
                code.add(parts[1])
        if len(parts) > 3 and parts[0] == "projects" and parts[2] == "kb":
            docs.add(parts[1])
    for project in sorted(code - docs):
        errors.append(
            f"projects/{project}: src/ changed but kb/ did not. Update kb/handoff.md "
            "(or commit with --no-verify if this really changes nothing)")


def main():
    if set(sys.argv[1:]) - {"--staged"}:
        sys.exit(__doc__)
    bundles = [p for p in ROOT.rglob("kb")
               if p.is_dir() and not SKIP & set(p.relative_to(ROOT).parts)]
    terms, variants = load_vocabulary()
    for kb in sorted(bundles):
        check_bundle(kb, terms, variants)
    for path in ROOT.rglob("*.md"):
        parts = path.relative_to(ROOT).parts
        if SKIP & set(parts) or "kb" in parts:
            continue
        text = path.read_text(encoding="utf-8")
        list(links(path, text))
        if path.name == "AGENTS.md" and len(text) > RULES_CHARS:
            errors.append(f"{rel(path)}: about {len(text) // 4} tokens. Move detail into kb/")
    if "--staged" in sys.argv:
        check_staged()

    for line in warnings:
        print("warning:", line)
    for line in errors:
        print("ERROR:  ", line)
    print(f"{len(bundles)} knowledge base(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
