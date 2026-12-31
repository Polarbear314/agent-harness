#!/usr/bin/env python3
"""Pull data center facts out of a folder of article .txt files with a local model.

Usage: python3 src/extract.py <article folder> <output folder> [--skip holdout.txt]

Each article is one .txt file: its URL on the first line, then the text. Articles listed
in the --skip file are never opened. Writes output.csv, and raw/<article>.json with the
model's quotes. Both folders must be outside this repo, because the repo is public.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REPO = PROJECT.parent.parent
RULES = PROJECT / "kb" / "extraction-rules.md"
MODEL = "qwen3.5:9b"
OLLAMA = "http://localhost:11434/api/chat"
COLUMNS = ["article", "url", "site", "capacity_mw", "status", "county"]
VALUES = ["status", "capacity_mw", "county"]  # status first, because capacity depends on it
STATUSES = ["operating", "under_construction", "proposed", "cancelled"]
CONTEXT = 16384       # tokens
MAX_CHARS = 30000     # a longer article could push the rules out of the context

TEXT = {"type": "string"}


def record(**fields):
    return {"type": "object", "required": list(fields), "properties": fields}


# The model answers small questions and the script applies the rules, because a 9B model
# is better at the first than the second. Fields are filled in this order.
SCHEMA = record(
    data_centers={"type": "array", "items": TEXT},
    sites={"type": "array", "items": record(
        kind={"type": "string", "enum": ["data center", "power plant", "other"]},
        project_name=TEXT, developer=TEXT, town=TEXT,
        status=record(quote=TEXT, value=TEXT),
        capacity_mw=record(quote=TEXT, measures={"type": "string", "enum": [
            "this data center", "power plant or grid", "several sites", "nothing"]}, value=TEXT),
        county=record(quote=TEXT, site_is_in_it={"type": "boolean"}, value=TEXT))})

REPLY_FORMAT = """
# Your reply

Reply with only JSON in this shape. This is the reply for the example above:

{"data_centers": ["Acme's Wiscasset data center", "Acme's site in Bath"],
 "sites": [
  {"kind": "data center", "project_name": "", "developer": "Acme", "town": "Wiscasset",
   "status": {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "value": "under_construction"},
   "capacity_mw": {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "measures": "this data center", "value": "100"},
   "county": {"quote": "", "site_is_in_it": false, "value": ""}},
  {"kind": "data center", "project_name": "", "developer": "Acme", "town": "Bath",
   "status": {"quote": "Acme also runs a site in Bath.", "value": "operating"},
   "capacity_mw": {"quote": "", "measures": "nothing", "value": ""},
   "county": {"quote": "", "site_is_in_it": false, "value": ""}}]}

1. "data_centers": list every data center site in the article, including one that is only
   used as a comparison. Then give each one an entry in "sites".
2. "project_name": the name of the project or campus, in full, exactly as the article writes
   it. "" if it has no name of its own. A description, like "Acme site in Bath" or "the Bath
   project", is not a name. "developer": the company that is building, planning or running
   it, in the shortest form the article uses. "town": the town it is in.
3. "quote": the whole sentence from the article that proves the value, word for word. If no
   sentence proves it, leave the quote and the value as "".
4. "measures": what the MW in that sentence is the size of.
5. "site_is_in_it": true only if the article says this site is in that county. It is false
   for a county that is nearby or that people come from.

If the article has no data center site, reply {"data_centers": [], "sites": []}.
"""


def outside_repo(folder):
    folder = Path(folder).expanduser().resolve()
    if folder == REPO or REPO in folder.parents:
        raise ValueError(f"{folder} is inside this public repo. Use a folder outside it.")
    return folder


def instructions():
    page = RULES.read_text(encoding="utf-8")
    return page.split("\n---\n", 1)[1].strip() + "\n" + REPLY_FORMAT


def ask_ollama(system, text):
    """Return the model's reply as text."""
    body = {
        "model": MODEL, "stream": False, "think": False, "format": SCHEMA,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": "The article:\n\n" + text}],
        "options": {"temperature": 0, "seed": 1, "presence_penalty": 0,
                    "num_ctx": CONTEXT, "num_predict": 4000},
    }
    request = urllib.request.Request(
        OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        reply = json.load(response)
    if reply.get("done_reason") == "length":
        raise ValueError("the model's reply was cut off")
    return reply["message"]["content"]


def flatten(text):
    """Ignore differences in capitals, spacing and quote marks when looking for a quote."""
    return re.sub(r"\s+", " ", re.sub("[\"'\u2018\u2019\u201c\u201d]", "", text)).strip().lower()


def is_name(phrase):
    """True for "Port of Bath Campus". False for a description, like "Acme site in Bath"."""
    return not any(w.islower() and w not in ("of", "the", "at", "and") for w in phrase.split())


def clean_value(name, value):
    """Return the value in its final form, or "" if it is not allowed."""
    value = value.strip()
    if name == "status":
        return value if value in STATUSES else ""
    if name == "capacity_mw":
        try:
            number = float(value.replace(",", ""))
        except ValueError:
            return ""
        return f"{number:.10g}" if math.isfinite(number) and number > 0 else ""
    return value


def site_name(site, text):
    """Apply the naming rule: project name, or developer plus town, or Unnamed plus town."""
    project, developer, town = (
        name if flatten(name) in flatten(text) else ""
        for name in (site[k].strip() for k in ("project_name", "developer", "town")))
    if project and is_name(project):
        return project
    return f"{developer or 'Unnamed'} {town}" if town else ""


def clean_site(site, text):
    """Return (row values, reasons any were blanked)."""
    row, blanked = {"site": site_name(site, text)}, []
    for name in VALUES:
        given, quote = site[name]["value"], flatten(site[name]["quote"])
        value = clean_value(name, given)
        reason = ""
        if given.strip() and not value:
            reason = "not an allowed value"
        elif value and (not quote or quote not in flatten(text)):
            reason = "quote is not in the article"
        elif value and name == "capacity_mw" and site[name]["measures"] != "this data center":
            reason = f"measures {site[name]['measures']}"
        elif value and name == "county" and not site[name]["site_is_in_it"]:
            reason = "the site is not in it"
        if reason:
            blanked.append(f"{name} {given!r}: {reason}")
            value = ""
        row[name] = value
    if not row["site"] and any(row[name] for name in VALUES):
        blanked.append("row dropped: no project name or town from the article")
    return row, blanked


def extract(article, contents, ask):
    """Return (rows, the model's reply, reasons values were blanked) for one article."""
    url, _, text = contents.partition("\n")
    url, text = url.strip(), text.strip()
    if not url.startswith(("http://", "https://")) or not text:
        raise ValueError("needs a URL on the first line, then the article text")
    if len(text) > MAX_CHARS:
        raise ValueError(f"longer than {MAX_CHARS} characters")
    reply = json.loads(ask(instructions(), text))
    rows, blanked = [], []
    for site in reply["sites"]:
        if site["kind"] != "data center":
            continue
        row, reasons = clean_site(site, text)
        blanked += [f"{row['site']}: {reason}" for reason in reasons]
        if row["site"] and any(row[name] for name in VALUES):
            rows.append({"article": article, "url": url, **row})
    # A row with only article and url shows that the article was read.
    empty = {name: "" for name in COLUMNS}
    return rows or [{**empty, "article": article, "url": url}], reply, blanked


def run(articles, output, skip, ask=ask_ollama):
    """Extract every article that is not skipped. Return the articles that failed."""
    articles, output = outside_repo(articles), outside_repo(output)
    paths = [p for p in sorted(articles.glob("*.txt")) if p.stem not in skip]
    if not paths:
        raise ValueError(f"no .txt files to read in {articles}")
    (output / "raw").mkdir(parents=True, exist_ok=True)
    rows, failed = [], []
    for path in paths:
        try:
            # A link in the folder must not lead back into the repo.
            contents = outside_repo(path).read_text(encoding="utf-8")
            found, reply, blanked = extract(path.stem, contents, ask)
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            failed.append(path.stem)
            print(f"{path.stem}: FAILED, {error}", file=sys.stderr)
            continue
        rows += found
        raw = {"model": MODEL, "reply": reply, "blanked": blanked}
        (output / "raw" / f"{path.stem}.json").write_text(
            json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{path.stem}: {sum(bool(r['site']) for r in found)} site(s), "
              f"{len(blanked)} value(s) blanked", flush=True)
    partial = output / "output.csv.partial"
    with open(partial, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(partial, output / "output.csv")
    return failed


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("articles")
    parser.add_argument("output")
    parser.add_argument("--skip", help="file listing articles to leave unopened, one per line")
    args = parser.parse_args()
    skip = set(Path(args.skip).read_text(encoding="utf-8").split()) if args.skip else set()
    try:
        failed = run(args.articles, args.output, skip)
    except (ValueError, OSError) as error:
        sys.exit(f"Stopped: {error}")
    if failed:
        sys.exit(f"Not in output.csv: {', '.join(failed)}")


if __name__ == "__main__":
    main()
