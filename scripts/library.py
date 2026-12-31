#!/usr/bin/env python3
"""Look after the knowledge base the way a library looks after its catalog.

Usage:
  python3 scripts/library.py find "<question>" [--project <slug>]   which pages to open
  python3 scripts/library.py test [--gate 0.8]                      can pages be found?
  python3 scripts/library.py shelf-read [--days 180]                what needs attention?

Tag and retirement rules are checked by scripts/lint_kb.py, using this file.
"""
import argparse
import datetime
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from lint_kb import ROOT, SKIP, frontmatter, strip_code

VOCABULARY = ROOT / "kb" / "library-science" / "vocabulary.json"
TESTS = ROOT / "kb" / "library-science" / "retrieval-tests.json"
STATUSES = {"draft", "stable", "deprecated"}
# Copied into every project, so they always look alike.
STANDARD = {"handoff.md", "tasks.md", "spec.md", "decisions.md"}
WEIGHTS = {"title": 3, "tags": 3, "description": 2, "body": 1}
STOP = set("a an and any are as at be been but by can did do does for from get got had has have how i if "
           "in into is it its me my no not of on or our should so that the their them then there this "
           "to up was we what when where which who why will with you your".split())


def load_vocabulary():
    terms = json.loads(VOCABULARY.read_text(encoding="utf-8"))["tags"]
    variants = {v: term for term, info in terms.items() for v in info.get("use_for", [])}
    return terms, variants


def read_tags(meta):
    value = meta.get("tags", "")
    try:
        found = json.loads(value)
    except ValueError:
        found = [t.strip().strip("\"'") for t in value.strip("[]").split(",")]
    return [str(t) for t in (found if isinstance(found, list) else [found]) if t]


def resolve(kb, page, target):
    """OKF paths start at the kb if they begin with /, otherwise at the page's folder."""
    return (kb / target.lstrip("/") if target.startswith("/") else page.parent / target).resolve()


def catalog_problems(kb, page, meta, terms, variants):
    """Return (errors, warnings) for one page's tags and status."""
    errors, warnings = [], []
    for tag in read_tags(meta):
        if tag in variants:
            errors.append(f"tag '{tag}' should be '{variants[tag]}'")
        elif tag not in terms:
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", tag):
                errors.append(f"tag '{tag}' must be lowercase-with-hyphens")
            else:
                warnings.append(f"tag '{tag}' is not in vocabulary.json. Use one that is, or add it")
    status, successor = meta.get("status"), meta.get("superseded_by")
    if status and status not in STATUSES:
        errors.append(f"status must be one of {', '.join(sorted(STATUSES))}")
    if status == "deprecated" and not successor and not meta.get("x-retired-reason"):
        errors.append("retired page needs superseded_by or x-retired-reason")
    if successor and status != "deprecated":
        errors.append("superseded_by needs status: deprecated")
    if successor and not resolve(kb, page, successor).is_file():
        errors.append(f"superseded_by points to a missing page: {successor}")
    return errors, warnings


def bundles():
    return sorted(p for p in ROOT.rglob("kb")
                  if p.is_dir() and not SKIP & set(p.relative_to(ROOT).parts))


def pages(kbs):
    for kb in kbs:
        for path in sorted(kb.rglob("*.md")):
            if path.name in ("index.md", "log.md"):
                continue
            text = path.read_text(encoding="utf-8")
            meta = frontmatter(text)
            if isinstance(meta, dict):
                yield kb, path, meta, text.split("\n---\n", 1)[1]


def words(text, variants):
    result = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP or len(word) < 2:
            continue
        word = variants.get(word, word)
        for part in word.split("-"):
            result.append(part[:-1] if len(part) > 3 and part.endswith("s")
                          and not part.endswith("ss") else part)
    return result


class Catalog:
    """BM25F search: rare words count more, and titles and tags count more than body text."""

    def __init__(self, kbs):
        _, self.variants = load_vocabulary()
        self.docs = []
        for kb, path, meta, body in pages(kbs):
            fields = {"title": meta.get("title", ""), "tags": " ".join(read_tags(meta)),
                      "description": meta.get("description", ""), "body": body}
            self.docs.append((kb, path, meta,
                              {f: Counter(words(t, self.variants)) for f, t in fields.items()}))
        seen = Counter(w for *_, f in self.docs for w in set().union(*f.values()))
        count = len(self.docs)
        self.idf = {w: math.log(1 + (count - n + 0.5) / (n + 0.5)) for w, n in seen.items()}
        self.average = {f: sum(sum(d[3][f].values()) for d in self.docs) / max(count, 1) or 1
                        for f in WEIGHTS}

    def search(self, question, limit=3):
        query, scored = set(words(question, self.variants)), []
        for kb, path, meta, fields in self.docs:
            if meta.get("status") == "deprecated":
                continue
            score = 0
            for word in query:
                weight = sum(w * fields[f][word] /
                             (0.25 + 0.75 * sum(fields[f].values()) / self.average[f])
                             for f, w in WEIGHTS.items() if fields[f][word])
                score += self.idf.get(word, 0) * weight * 2.2 / (weight + 1.2)
            if score:
                scored.append((score, path, meta))
        scored.sort(key=lambda item: (-item[0], str(item[1])))
        return scored[:limit]


def find(args):
    kbs = [ROOT / "kb"]
    if args.project:
        kb = ROOT / "projects" / args.project / "kb"
        if not kb.is_dir():
            sys.exit(f"No such project: {args.project}")
        kbs.append(kb)
    results = Catalog(kbs).search(args.question)
    if not results:
        print("No page matches. Say the knowledge base does not cover this.")
    for _, path, meta in results:
        print(f"{path.relative_to(ROOT).as_posix()}\n    {meta.get('description', '')}")


def test(args):
    catalog, recalls = Catalog([ROOT / "kb"]), []
    for item in json.loads(TESTS.read_text(encoding="utf-8")):
        expected = {ROOT / "kb" / p for p in item["pages"]}
        missing = [p for p in expected if not p.is_file()]
        if missing:
            sys.exit(f"retrieval-tests.json names a missing page: {missing[0].relative_to(ROOT)}")
        got = [path for _, path, _ in catalog.search(item["question"])]
        recalls.append(len(expected & set(got)) / len(expected))
        if recalls[-1] < 1:
            print(f"MISSED  {item['question']}")
            for path in sorted(expected - set(got)):
                print(f"   wanted {path.relative_to(ROOT).as_posix()}")
            print("   got    " + ", ".join(p.relative_to(ROOT / 'kb').as_posix() for p in got))
    recall = sum(recalls) / len(recalls)
    print(f"{len(recalls)} questions, {recall:.0%} of the right pages were in the top 3")
    if args.gate is not None and recall < args.gate:
        sys.exit(f"Below the gate of {args.gate:.0%}")


def shelf_read(args):
    kbs, today, notes = bundles(), datetime.date.today(), []
    catalog = Catalog(kbs)
    for kb, path, meta, _ in catalog.docs:
        name = path.relative_to(ROOT).as_posix()
        if meta.get("status") == "deprecated":
            continue
        try:
            age = (today - datetime.date.fromisoformat(meta.get("timestamp", ""))).days
        except ValueError:
            continue
        if age > args.days:
            notes.append(f"OLD      {name}: {age} days. Is it still true?")
        due = meta.get("stale_after", "")[:10]
        if due and due <= today.isoformat():
            notes.append(f"DUE      {name}: review date was {due}")
        if kb != ROOT / "kb" and meta.get("type") == "Lesson":
            notes.append(f"PROMOTE? {name}: would this lesson help other projects?")

    def vector(fields):
        total = Counter()
        for field, weight in WEIGHTS.items():
            for word, n in fields[field].items():
                total[word] += weight * n
        return {w: (1 + math.log(n)) * catalog.idf[w] for w, n in total.items()}

    items = [(p, vector(f)) for _, p, m, f in catalog.docs
             if p.name not in STANDARD and m.get("status") != "deprecated"]
    for i, (first, a) in enumerate(items):
        for second, b in items[i + 1:]:
            size = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
            alike = sum(v * b.get(w, 0) for w, v in a.items()) / size if size else 0
            if alike >= 0.5:
                notes.append(f"ALIKE    {first.relative_to(ROOT).as_posix()} and "
                             f"{second.relative_to(ROOT).as_posix()}: merge, or keep the shared "
                             "part in one place?")
    print("\n".join(sorted(notes)) or "Nothing needs attention.")
    print(f"\n{len(catalog.docs)} pages in {len(kbs)} knowledge base(s). These are prompts to "
          "look, not errors.")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    sub = commands.add_parser("find")
    sub.add_argument("question")
    sub.add_argument("--project")
    sub.set_defaults(run=find)
    sub = commands.add_parser("test")
    sub.add_argument("--gate", type=float)
    sub.set_defaults(run=test)
    sub = commands.add_parser("shelf-read")
    sub.add_argument("--days", type=int, default=180)
    sub.set_defaults(run=shelf_read)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
