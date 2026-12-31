#!/usr/bin/env python3
"""The parts of turning a source into pages that do not need a model.

Usage:
  python3 scripts/wiki.py extract <file, folder or URL>...    get plain text into .cache/sources/
  python3 scripts/wiki.py scaffold <folder> <kb folder>       one draft page for each text file
  python3 scripts/wiki.py index <kb folder>                   add missing pages to index.md files
  python3 scripts/wiki.py verify <page or folder> <text>...   find numbers and quotes not in the source

Reads PDF, HTML, DOCX, MD and TXT. PDFs need pdftotext (brew install poppler) or pypdf.
"""
import argparse
import datetime
import html.parser
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from lint_kb import ROOT, frontmatter

OUT = ROOT / ".cache" / "sources"
KINDS = {".pdf", ".html", ".htm", ".docx", ".md", ".txt"}


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "source"


# --- extract ---------------------------------------------------------------------

class PageText(html.parser.HTMLParser):
    """Keep headings, lists, tables and code. Drop scripts, menus and footers."""
    DROP = {"script", "style", "nav", "footer", "noscript", "svg", "template"}
    BLOCK = {"p", "div", "section", "article", "br", "tr", "table", "ul", "ol", "blockquote", "main"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.pre = [], 0, 0

    def handle_starttag(self, tag, attrs):
        if tag in self.DROP:
            self.skip += 1
        elif tag == "pre":
            self.pre += 1
            self.out.append("\n\n```\n")
        elif re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.DROP:
            self.skip = max(0, self.skip - 1)
        elif tag == "pre" and self.pre:
            self.pre -= 1
            self.out.append("\n```\n")
        elif tag in self.BLOCK or re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data if self.pre else re.sub(r"\s+", " ", data))


def html_text(markup):
    parser = PageText()
    parser.feed(markup)
    parser.close()
    return re.sub(r"\n[ \t]*(\n[ \t]*)+", "\n\n", "".join(parser.out)).strip()


def pdf_text(path):
    if shutil.which("pdftotext"):
        done = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True)
        if done.returncode:
            raise ValueError(done.stderr.decode(errors="replace").strip() or "pdftotext failed")
        pages = done.stdout.decode("utf-8", errors="replace").split("\f")
        pages = pages[:-1] if pages and not pages[-1].strip() else pages
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("PDFs need pdftotext (brew install poppler) or pypdf") from None
        pages = [p.extract_text() or "" for p in PdfReader(str(path)).pages]
    empty = [str(i) for i, p in enumerate(pages, 1) if len(p.strip()) < 20]
    if len(empty) == len(pages):
        raise ValueError("no text found. It is probably scanned, so run OCR first (ocrmypdf in.pdf out.pdf)")
    if empty:
        print(f"  warning: almost no text on page(s) {', '.join(empty)}. Look at them by eye")
    return "\n\n".join(f"[[page {i}]]\n{p.rstrip()}" for i, p in enumerate(pages, 1))


def docx_text(path):
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as archive:
        body = ET.fromstring(archive.read("word/document.xml"))
    lines = []
    for paragraph in body.iter(w + "p"):
        text = "".join("\t" if n.tag == w + "tab" else n.text or ""
                       for n in paragraph.iter() if n.tag in (w + "t", w + "tab"))
        style = paragraph.find(f"{w}pPr/{w}pStyle")
        heading = re.fullmatch(r"Heading(\d)", style.get(w + "val", "")) if style is not None else None
        lines.append("#" * int(heading[1]) + " " + text if heading else text)
    return "\n\n".join(line for line in lines if line.strip())


def read_source(path):
    kind = path.suffix.lower()
    if kind == ".pdf":
        return pdf_text(path)
    if kind == ".docx":
        return docx_text(path)
    text = path.read_text(encoding="utf-8", errors="replace")
    return html_text(text) if kind in (".html", ".htm") else text


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "agent-harness wiki.py"})
    with urllib.request.urlopen(request, timeout=60) as response:
        kind = response.headers.get_content_type()
        if kind not in ("text/html", "text/plain", "text/markdown"):
            raise ValueError(f"it is {kind}. Download the file and extract that")
        text = response.read().decode(response.headers.get_content_charset() or "utf-8", "replace")
    return html_text(text) if kind == "text/html" else text


def extract(args):
    jobs, failed = [], 0
    for source in args.sources:
        if re.match(r"https?://", source):
            jobs.append((source, slugify(re.sub(r"^https?://(www\.)?", "", source)), lambda s=source: fetch(s)))
            continue
        path = Path(source).expanduser()
        if not path.exists():
            sys.exit(f"No such file or folder: {path}")
        files = [path] if path.is_file() else sorted(
            f for f in path.rglob("*") if f.is_file() and f.suffix.lower() in KINDS
            and not any(p.startswith(".") for p in f.relative_to(path).parts))
        if path.is_file() and path.suffix.lower() not in KINDS:
            sys.exit(f"Cannot read {path.suffix or 'files without a type'}. Use {', '.join(sorted(KINDS))}")
        for f in files:
            name = f.stem if path.is_file() else f"{path.resolve().name} {f.relative_to(path).with_suffix('')}"
            jobs.append((str(f), slugify(name), lambda f=f: read_source(f)))
    OUT.mkdir(parents=True, exist_ok=True)
    used = set()
    for source, slug, read in jobs:
        try:
            text = read()
            if not text.strip():
                raise ValueError("no text found")
        except (ValueError, OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
            print(f"FAILED {source}: {error}")
            failed += 1
            continue
        name, n = slug, 2
        while name in used:
            name, n = f"{slug}-{n}", n + 1
        used.add(name)
        target = OUT / f"{name}.txt"
        target.write_text(f"[[source {source}]]\n[[extracted {datetime.date.today()}]]\n\n{text}\n",
                          encoding="utf-8")
        size = len(text) // 4
        print(f"{target.relative_to(ROOT)}: about {size:,} tokens, {len(text.splitlines()):,} lines")
        if size > 15000:
            print("  Read it in chunks. Do not plan pages until you have read all of it.")
    sys.exit(1 if failed else 0)


# --- scaffold and index ------------------------------------------------------------

def inside_kb(folder):
    path = Path(folder).resolve()
    if ROOT not in path.parents or "kb" not in path.relative_to(ROOT).parts:
        sys.exit("The kb folder must be inside a kb/ in this repo.")
    return path


def scaffold(args):
    source, dest = Path(args.source).expanduser(), inside_kb(args.dest)
    files = sorted(f for f in source.rglob("*") if f.is_file() and f.suffix.lower() in (".md", ".txt")
                   and not any(p.startswith(".") for p in f.relative_to(source).parts))
    if not files:
        sys.exit(f"No .md or .txt files in {source}")
    made = 0
    for f in files:
        rel = f.relative_to(source)
        target = dest.joinpath(*(slugify(p) for p in rel.parent.parts), slugify(f.stem) + ".md")
        if target.name in ("index.md", "log.md"):
            target = target.with_name(f"{target.stem}-page.md")
        if target.exists():
            print(f"kept existing {target.relative_to(ROOT)}")
            continue
        text = f.read_text(encoding="utf-8", errors="replace").strip()
        if isinstance(frontmatter(text), dict):
            text = text.split("\n---\n", 1)[1].strip()
        title = f.stem.replace("-", " ").replace("_", " ").replace('"', "").strip().capitalize()
        heading = "" if text.startswith("# ") else f"# {title}\n\n"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            f'---\ntype: "Reference"\ntitle: "{title}"\ndescription: "TODO"\ntags: ["sources"]\n'
            f'timestamp: "{datetime.date.today()}"\nstatus: "draft"\n---\n\n{heading}{text}\n\n'
            f"Source: {rel.as_posix()}\n", encoding="utf-8")
        made += 1
    print(f"Made {made} draft page(s) in {dest.relative_to(ROOT)}. For each one: write the "
          "description, choose tags, fix links, then remove the status line.")


def index(args):
    dest = inside_kb(args.dest)
    if not dest.is_dir():
        sys.exit(f"No such folder: {dest}")
    folders = sorted({p.parent for p in dest.rglob("*.md")}, key=lambda p: -len(p.parts))
    # A folder that only holds other folders still needs an index to be reachable.
    for folder in list(folders):
        while folder != dest:
            folder = folder.parent
            if folder not in folders:
                folders.append(folder)
    for folder in sorted(set(folders), key=lambda p: -len(p.parts)):
        path = folder / "index.md"
        text = path.read_text(encoding="utf-8") if path.exists() else \
            f"# {folder.name.replace('-', ' ').capitalize()}\n"
        linked = {(folder / t.split("#")[0]).resolve() for t in re.findall(r"\]\(([^)\s]+)\)", text)}
        new = []
        for page in sorted(folder.glob("*.md")):
            meta = frontmatter(page.read_text(encoding="utf-8"))
            if page.name in ("index.md", "log.md") or page.resolve() in linked:
                continue
            if isinstance(meta, dict) and meta.get("status") != "deprecated":
                new.append(f"* [{meta.get('title') or page.stem}]({page.name}) - {meta.get('description', '')}")
        for sub in sorted(p for p in folder.iterdir() if p.is_dir() and any(p.rglob("*.md"))):
            if (sub / "index.md").resolve() not in linked:
                new.append(f"* [{sub.name.replace('-', ' ').capitalize()}]({sub.name}/index.md) - "
                           "Pages in this folder")
        if new:
            gap = "\n" if text.rstrip().splitlines()[-1].startswith("* ") else "\n\n"
            path.write_text(text.rstrip() + gap + "\n".join(new) + "\n", encoding="utf-8")
            print(f"{path.relative_to(ROOT)}: added {len(new)}")
    above = dest.parent / "index.md"
    if above.exists() and f"({dest.name}/index.md)" not in above.read_text(encoding="utf-8"):
        print(f"Now link {dest.name}/index.md from {above.relative_to(ROOT)}")


# --- verify --------------------------------------------------------------------------

NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")


def plain(text):
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u00a0", " ")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", re.sub(r"-\n\s*", "-", text)).lower()


def verify(args):
    target = Path(args.pages)
    found = sorted(target.rglob("*.md")) if target.is_dir() else [target]
    found = [p for p in found if p.name not in ("index.md", "log.md")]
    if not found or not all(p.is_file() for p in found):
        sys.exit(f"No pages at {target}")
    source = ""
    for name in args.text:
        text = Path(name).read_text(encoding="utf-8", errors="replace")
        source += "\n" + re.sub(r"^\[\[(source|extracted|page) .*\]\]$", "", text, flags=re.M)
    numbers = {n.replace(",", "").rstrip(".") for n in NUMBER.findall(source)}
    squashed = re.sub(r"[\s-]", "", plain(source))
    problems = checked = 0
    for page in found:
        body = page.read_text(encoding="utf-8")
        if body.startswith("---\n"):
            body = body.split("\n---\n", 1)[-1]
        for number, line in enumerate(body.splitlines(), 1):
            if line.startswith("Source:"):
                continue
            line = re.sub(r"\]\([^)]*\)", "]", line)                       # link targets
            line = re.sub(r"\((?:pp?\.|page|pages|section) ?[^)]*\)", "", line, flags=re.I)  # locators
            line = re.sub(r"^\s*(?:#+ )?\d+[.)] ", "", line)               # list numbers
            for value in NUMBER.findall(line):
                checked += 1
                if value.replace(",", "") not in numbers:
                    print(f"{page}: {value} is not in the source: {line.strip()[:90]}")
                    problems += 1
            for quote in re.findall(r'"([^"]{12,})"|\u201c([^\u201d]{12,})\u201d', line):
                checked += 1
                quote = quote[0] or quote[1]
                if re.sub(r"[\s-]", "", plain(quote)).rstrip(".,") not in squashed:
                    print(f"{page}: quote is not in the source: {quote[:90]}")
                    problems += 1
    print(f"{len(found)} page(s), {checked} numbers and quotes checked, {problems} not found")
    print("This cannot tell whether a number is used correctly. Still read a sample against the source.")
    sys.exit(1 if problems else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    sub = commands.add_parser("extract")
    sub.add_argument("sources", nargs="+")
    sub.set_defaults(run=extract)
    sub = commands.add_parser("scaffold")
    sub.add_argument("source")
    sub.add_argument("dest")
    sub.set_defaults(run=scaffold)
    sub = commands.add_parser("index")
    sub.add_argument("dest")
    sub.set_defaults(run=index)
    sub = commands.add_parser("verify")
    sub.add_argument("pages")
    sub.add_argument("text", nargs="+")
    sub.set_defaults(run=verify)
    args = parser.parse_args()
    try:
        args.run(args)
    except urllib.error.URLError as error:
        sys.exit(f"Could not fetch it: {error}")


if __name__ == "__main__":
    main()
