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


def one_of(*values):
    return {"type": "string", "enum": list(values)}


YES_NO = {"type": "boolean"}

# The model answers small questions and the script applies the rules, because a 9B model
# is better at the first than the second. Fields are filled in this order.
SCHEMA = record(
    data_centers={"type": "array", "items": TEXT},
    sites={"type": "array", "items": record(
        kind=one_of("data center", "power plant", "other"),
        project_name=TEXT, developer=TEXT,
        developer_role=one_of("builds, plans or runs it", "only owns the property", "none named"),
        town=TEXT, place=TEXT,
        status=record(quote=TEXT, value=TEXT, on_hold=YES_NO, stage_before_hold=TEXT),
        another_part_being_built=YES_NO,
        mw_figures={"type": "array", "items": record(quote=TEXT, mw=TEXT, covers=one_of(
            "phase being built", "running now", "full total", "other"))},
        county=record(quote=TEXT, site_is_in_it=YES_NO, value=TEXT))})

REPLY_FORMAT = """
# Your reply

Reply with only JSON in this shape. This is the reply for the example above:

{"data_centers": ["Acme's Wiscasset data center", "Acme's site in Bath"],
 "sites": [
  {"kind": "data center", "project_name": "", "developer": "Acme",
   "developer_role": "builds, plans or runs it", "town": "Wiscasset", "place": "",
   "status": {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "value": "under_construction", "on_hold": false, "stage_before_hold": ""},
   "another_part_being_built": false,
   "mw_figures": [
    {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "mw": "100", "covers": "phase being built"},
    {"quote": "The campus could reach 500 MW.", "mw": "500", "covers": "full total"}],
   "county": {"quote": "", "site_is_in_it": false, "value": ""}},
  {"kind": "data center", "project_name": "", "developer": "Acme",
   "developer_role": "builds, plans or runs it", "town": "Bath", "place": "",
   "status": {"quote": "Acme also runs a site in Bath.", "value": "operating", "on_hold": false, "stage_before_hold": ""},
   "another_part_being_built": false,
   "mw_figures": [],
   "county": {"quote": "", "site_is_in_it": false, "value": ""}}]}

1. "data_centers": list every data center site in the article, including one that is only
   used as a comparison. Then give each one an entry in "sites",
   even if it is only planned or the article does not name its town.
2. "project_name": the name of the project or campus, in full, exactly as the article writes
   it. "" if it has no name of its own. A description, like "Acme site in Bath" or "the Bath
   project", is not a name. An industrial or business park is a place, not a project name.
3. "developer": the company that is building, planning or running the data center, in the
   shortest form the article uses. "developer_role": what the article says it does. Someone
   who owns the land or building, and is not said to be building the data center, "only
   owns the property".
4. "town": the town it is in.
   "place": only if the article gives no town, the place it does give, exactly as written,
   such as a lake, a business park or a county.
5. "quote": the whole sentence from the article that proves the value, word for word. If no
   sentence proves it, leave the quote and the value as "".
6. "on_hold": true if the article says the project is on hold or paused.
   "stage_before_hold": if so, the status it had before that.
7. "another_part_being_built": true if part of the site is running and another part is still
   being built.
8. "mw_figures": every number of MW or GW in the article that is about this site, one entry
   each. "mw": the number in MW. "covers": what that number is the size of:
   "phase being built": only the part under construction now
   "running now": only what is in operation now
   "full total": the whole site when finished, or the only size given for the site
   "other": a power plant, grid connection, another site, or anything else
9. "site_is_in_it": true only if the article says this site is in that county. It is false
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
                    "num_ctx": CONTEXT, "num_predict": 6000},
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


def quote_in(quote, text):
    """True if the article has this quote. A quote may start or end with "..."."""
    quote = flatten(quote)
    words = re.sub(r"^(\.{3,}|\u2026)|(\.{3,}|\u2026)$", "", quote).strip()
    if words != quote and len(words.split()) < 3:
        return False
    return bool(words) and words in flatten(text)


def is_name(phrase):
    """True for "Port of Bath Campus". False for a description, like "Acme site in Bath"."""
    return not any(w.islower() and w not in ("of", "the", "at", "and") for w in phrase.split())


FACILITY = re.compile(
    r"(?:(?:(?:St|Mt|Ft|[A-Z])\.|[A-Z][\w&\u2019'-]*)[ \n])+(?:Data Cent(?:er|re)|Campus|Tech(?:nology)? Park)(?: Campus)?\b")
NOT_IN_NAME = set("The A An At In On Of For To By From Near With Inside Its Their Our This That "
                  "When While As After Before Since If But And Both Unlike New".split())
GENERIC = {"Data", "Center", "Centre", "Campus", "Tech", "Technology", "Park"}
SCHOOL = {"University", "College", "School", "Hospital"}


def is_heading(line):
    """Headlines capitalize every word, so names cannot be told apart in them."""
    words = [w for w in line.split() if w[0].isalpha()]
    return (not re.search(r"[.!?:;,][\"'\u2019\u201d)]*$", line.strip())
            and sum(w[0].isupper() for w in words) > len(words) / 2)


def facility_names(text):
    """Find names like "Harlow Data Center" or "Dunmore Campus" in the article."""
    body = "\n".join("" if is_heading(line) else line for line in text.split("\n"))
    names = []
    for match in FACILITY.findall(body):
        words = match.split()
        # In "Acme's Dunmore Campus" the name starts after the owner.
        for i, word in enumerate(words):
            if re.search(r"['\u2019]s?$", word):
                words = words[i + 1:]
                break
        while words and words[0] in NOT_IN_NAME:
            words = words[1:]
        if set(words) - GENERIC and not set(words) & SCHOOL and " ".join(words) not in names:
            names.append(" ".join(words))
    # Prefer "Dunmore Campus" to "Acme Dunmore Campus" when the article uses both.
    return [n for n in names if not any(n.endswith(" " + other) for other in names)]


def facility_for(site, others, reply, text):
    """The one facility name in the article that must be this site's, or ""."""
    taken = {flatten(s["project_name"]) for s in others}
    names = [n for n in facility_names(text) if flatten(n) not in taken]
    listed = flatten(" | ".join(reply["data_centers"]))
    all_covered = len(reply["data_centers"]) <= len(others) + 1

    def shares(field, name):
        """The name contains this site's town or developer, and no other site has the same."""
        word = flatten(site[field])
        return (word and re.search(rf"\b{re.escape(word)}\b", flatten(name))
                and all(flatten(s[field]) != word for s in others))

    fits = [n for n in names if shares("town", n) or (all_covered and shares("developer", n))]
    if not fits and not others and all_covered:
        fits = [n for n in names if flatten(n) in listed]
    return fits[0] if len(fits) == 1 else ""


CRYPTO_MINE = re.compile(r"\b(bitcoin|crypto\w*)[\s-]+min(e|es|er|ers|ing)\b", re.I)
PARK = re.compile(r"\b(industrial|business) park$", re.I)
ON_HOLD = re.compile(r"\b(on hold|paus(e|ed|ing)|suspend(ed|s)?)\b", re.I)
POWER = re.compile(r"(\d[\d,]*(?:\.\d+)?)[\s-]*(MW|megawatts?|GW|gigawatts?)\b", re.I)
UNIT = r"(?:[\s-]*(?:MW|megawatts?|GW|gigawatts?))?"
VAGUE_BEFORE = re.compile(
    r"(\b(at least|more than|over|above|exceed(s|ing)?|no less than|minimum of|between)"
    rf"|\d{UNIT}\s*(to|-|\u2013|\u2014)|\bbetween\b.{{1,30}}\band)\s*$", re.I)
VAGUE_AFTER = re.compile(r"^(\s*(to|-|\u2013|\u2014)\s*\d|\s*\+|\s*or more\b|-plus\b)", re.I)


def number(text):
    try:
        value = float(text.strip().replace(",", ""))
    except ValueError:
        return None
    return round(value, 6) if math.isfinite(value) and value > 0 else None


def stated_mw(quote):
    """Return {MW: True if exact, False for "at least 100 MW" or part of a range}."""
    found = {}
    for match in POWER.finditer(quote):
        scale = 1000 if match[2].lower().startswith("g") else 1
        vague = VAGUE_BEFORE.search(quote[:match.start()]) or VAGUE_AFTER.search(quote[match.end():])
        found[round((number(match[1]) or 0) * scale, 6)] = not vague
    return found


def clean_figures(site, text):
    """Return ([(covers, MW)], reasons any were dropped). MW is None if it is not exact."""
    figures, dropped = [], []
    for figure in site["mw_figures"]:
        if figure["covers"] == "other":
            continue
        value, stated = number(figure["mw"]), stated_mw(figure["quote"])
        if value and value not in stated and value * 1000 in stated:
            value *= 1000  # the model copied a GW number
        if not quote_in(figure["quote"], text):
            dropped.append(f"mw {figure['mw']!r}: quote is not in the article")
        elif not stated:
            dropped.append(f"mw {figure['mw']!r}: no MW in the quote")
        else:
            figures.append((figure["covers"], value if stated.get(value) else None))
    return figures, dropped


def pick_capacity(status, figures, another_part_being_built=False):
    """Return the one capacity that matches the status, or "" if none or several do."""
    def sizes(covers):
        return {mw for name, mw in figures if name == covers}

    phase, running, total = sizes("phase being built"), sizes("running now"), sizes("full total")
    if status == "operating":
        match = running or (set() if another_part_being_built else total)
    elif status == "under_construction":
        match = phase or total
    elif status in ("proposed", "cancelled"):
        match = total or phase
    else:
        match = set() if phase or running else total
    if len(match) != 1 or None in match:
        return ""
    return f"{match.pop():.10g}"


def clean_status(site, text):
    """Return (status, reason it was changed or "")."""
    given = site["status"]
    value = given["value"].strip()
    if not value:
        return "", ""
    if value not in STATUSES:
        return "", f"status {value!r}: not an allowed value"
    if not quote_in(given["quote"], text):
        return "", f"status {value!r}: quote is not in the article"
    if value == "cancelled" and given["on_hold"] and ON_HOLD.search(text):
        before = given["stage_before_hold"].strip()
        before = before if before in STATUSES and before != "cancelled" else ""
        return before, f"status 'cancelled': on hold, so {before or 'blank'}"
    return value, ""


def clean_county(site, text):
    """Return (county, reason it was blanked or "")."""
    given = site["county"]
    value = re.sub(r"\s+County$", "", given["value"].strip())
    if not value:
        return "", ""
    if not quote_in(given["quote"], text):
        return "", f"county {value!r}: quote is not in the article"
    if not given["site_is_in_it"]:
        return "", f"county {value!r}: the site is not in it"
    return value, ""


def clean_names(site, text):
    """Return the site with only names that are in the article and used for the right thing."""
    site = dict(site)
    for name in ("project_name", "developer", "town", "place"):
        value = site[name].strip()
        site[name] = value if flatten(value) in flatten(text) else ""
    if site["developer_role"] == "only owns the property":
        site["developer"] = ""
    # "Alder" is not a town if the article only ever says "Alder County".
    if site["town"] and not re.search(rf"\b{re.escape(site['town'])}\b(?!\s+County\b)", text, re.I):
        site["town"], site["place"] = "", site["place"] or site["town"] + " County"
    if PARK.search(site["project_name"]):
        site["place"], site["project_name"] = site["project_name"], ""
    if not is_name(site["project_name"]):
        site["project_name"] = ""
    return site


def is_data_center(site):
    """False for other kinds of site, and for crypto mines, which articles often call data centers."""
    quotes = [site["status"]["quote"], site["county"]["quote"],
              *(f["quote"] for f in site["mw_figures"])]
    return site["kind"] == "data center" and not any(CRYPTO_MINE.search(q) for q in quotes)


def group_sites(sites):
    """Put entries with the same developer and town together: they are one site."""
    groups = {}
    for i, site in enumerate(sites):
        developer, town = flatten(site["developer"]), flatten(site["town"])
        groups.setdefault((developer, town) if developer and town else i, []).append(site)
    return list(groups.values())


def site_name(group, sites, reply, text, county):
    """Apply the naming rule: project or facility name, or developer or Unnamed plus place."""
    for site in group:
        if site["project_name"]:
            return site["project_name"]
    site, others = group[0], [s for s in sites if not any(s is g for g in group)]
    where = site["town"] or site["place"] or (county and f"{county} County")
    return (facility_for(site, others, reply, text)
            or (f"{site['developer'] or 'Unnamed'} {where}" if where else ""))


def clean_group(group, sites, reply, text):
    """Return (row values, reasons any were blanked) for the entries that are one site."""
    notes, statuses, counties, figures = [], [], set(), []
    for site in group:
        status, reason = clean_status(site, text)
        county, county_reason = clean_county(site, text)
        found, dropped = clean_figures(site, text)
        notes += [r for r in (reason, county_reason) if r] + dropped
        statuses.append(status)
        counties |= {county} - {""}
        figures.append(found)
    # The furthest stage wins, so a site with any part operating is operating.
    status = next((s for s in STATUSES if s in statuses), "")
    building = (any(s["another_part_being_built"] for s in group)
                or "under_construction" in statuses)
    matching = [f for s, found in zip(statuses, figures) if s == status for f in found]
    county = counties.pop() if len(counties) == 1 else ""
    row = {"site": site_name(group, sites, reply, text, county), "status": status,
           "capacity_mw": pick_capacity(status, matching, building), "county": county}
    if not row["site"] and any(row[name] for name in VALUES):
        notes.append("row dropped: no project name, town or place from the article")
    return row, notes


def extract(article, contents, ask):
    """Return (rows, the model's reply, reasons values were blanked) for one article."""
    url, _, text = contents.partition("\n")
    url, text = url.strip(), text.strip()
    if not url.startswith(("http://", "https://")) or not text:
        raise ValueError("needs a URL on the first line, then the article text")
    if len(text) > MAX_CHARS:
        raise ValueError(f"longer than {MAX_CHARS} characters")
    reply = json.loads(ask(instructions(), text))
    sites = [clean_names(s, text) for s in reply["sites"] if is_data_center(s)]
    rows, blanked = [], []
    for group in group_sites(sites):
        row, notes = clean_group(group, sites, reply, text)
        blanked += [f"{row['site']}: {note}" for note in notes]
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
