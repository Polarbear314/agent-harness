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
MAX_GAP = 400         # characters that "..." in a quote may stand for
NEAR = 500            # characters, about one paragraph
MAX_CHARS = 30000     # a longer article could push the rules out of the context

TEXT = {"type": "string"}


def record(**fields):
    return {"type": "object", "required": list(fields), "properties": fields}


def one_of(*values):
    return {"type": "string", "enum": list(values)}


YES_NO = {"type": "boolean"}

# The model answers small questions and the script applies the rules, because a 9B model
# is better at the first than the second. Fields are filled in this order.
MAIN, IN_TURN = "the article is about it", "one of several sites the article reports on in turn"
STEPS = {
    "operating: running now": "operating",
    "under_construction: being built now": "under_construction",
    "proposed: approved, but not being built yet": "proposed",
    "proposed: planned, or waiting for a decision": "proposed",
    "cancelled: withdrawn, rejected or over": "cancelled",
    "not stated": ""}
SCHEMA = record(
    article_is_about=TEXT,
    covers=one_of("one site", "several sites in turn"),
    data_centers={"type": "array", "items": TEXT},
    shared_county=record(quote=TEXT, value=TEXT),
    sites={"type": "array", "items": record(
        role=one_of(MAIN, IN_TURN, "another project of the same company",
                    "background, comparison or passing mention"),
        kind=one_of("data center", "power plant", "other"),
        project_name=TEXT, developer_person=TEXT, developer=TEXT,
        developer_role=one_of("builds, plans or runs it", "only owns the property", "none named"),
        town=TEXT, place=TEXT,
        status=record(quote=TEXT, step=one_of(*STEPS), on_hold=YES_NO,
                      step_before_hold=one_of(*STEPS)),
        part_already_running=record(quote=TEXT, answer=YES_NO),
        another_part_being_built=YES_NO,
        mw_figures={"type": "array", "items": record(quote=TEXT, mw=TEXT, covers=one_of(
            "phase being built", "running now", "full total",
            "power plant or generation", "power from a utility or the grid", "other"))},
        county=record(quote=TEXT, site_is_in_it=YES_NO, value=TEXT))})

REPLY_FORMAT = """
# Your reply

Reply with only JSON in this shape. This is the reply for the example above:

{"article_is_about": "Acme building a data center in Wiscasset",
 "covers": "one site",
 "data_centers": ["Acme's Wiscasset data center", "Acme's site in Bath"],
 "shared_county": {"quote": "", "value": ""},
 "sites": [
  {"role": "the article is about it", "kind": "data center", "project_name": "", "developer_person": "", "developer": "Acme",
   "developer_role": "builds, plans or runs it", "town": "Wiscasset", "place": "",
   "status": {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "step": "under_construction: being built now", "on_hold": false, "step_before_hold": "not stated"},
   "part_already_running": {"quote": "", "answer": false},
   "another_part_being_built": false,
   "mw_figures": [
    {"quote": "Acme has begun building the 100 MW first phase of its Wiscasset data center.", "mw": "100", "covers": "phase being built"},
    {"quote": "The campus could reach 500 MW.", "mw": "500", "covers": "full total"}],
   "county": {"quote": "", "site_is_in_it": false, "value": ""}},
  {"role": "another project of the same company", "kind": "data center", "project_name": "", "developer_person": "", "developer": "Acme",
   "developer_role": "builds, plans or runs it", "town": "Bath", "place": "",
   "status": {"quote": "Acme also runs a site in Bath.", "step": "operating: running now", "on_hold": false, "step_before_hold": "not stated"},
   "part_already_running": {"quote": "Acme also runs a site in Bath.", "answer": true},
   "another_part_being_built": false,
   "mw_figures": [],
   "county": {"quote": "", "site_is_in_it": false, "value": ""}}]}

1. "article_is_about": what the article reports, in a few words. Use the headline.
   "covers": "several sites in turn" only if the article is a roundup, or gives another
   site a section of its own. If it has one main site and mentions others, it is "one site".
2. "data_centers": every data center site in the article, including background ones.
3. "shared_county": the county, if the article says that its data centers are in one county,
   such as "Three data centers are planned in Larch County". Else "".
4. "sites": one entry for each site in "data_centers", the main one first.
   "role": why the article mentions this site.
   "the article is about it": the news is about this site. Usually only one site.
   "one of several sites the article reports on in turn": only in a roundup. There, every
   site with its own paragraph gets this role, even one that is small, withdrawn or only planned.
   "another project of the same company": named to show what else the company has.
   "background, comparison or passing mention": anything else.
5. "project_name": the name of the project or campus, in full, exactly as the article writes
   it. "" if it has no name of its own. A description, like "Acme site in Bath" or "the Bath
   project", is not a name. An industrial or business park is a place, not a project name.
6. "developer_person": the person behind it, if the article names one. "developer": the
   company that is building, planning or running the data center, in the shortest form the
   article uses. Give a person here only if the article names no company.
   "developer_role": what the article says it does. Someone who owns the land or building,
   and is not said to be building the data center, "only owns the property".
7. "town": the town it is in, or the town the article says it is near.
   "place": only if the article gives no town, the place it does give, exactly as written,
   such as a lake, a business park or a county.
8. "quote": one whole sentence from the article that proves the value, word for word. Never
   join two sentences or leave words out. The sentence must have the value in it. If no
   sentence proves it, use "".
9. "step": the latest step this site has reached. Approval, a permit or a rezoning is not
   building. If one body said no but another vote is still to come, it is "proposed:
   planned, or waiting for a decision".
   "on_hold": true if the article says the project is on hold or paused.
   "step_before_hold": if so, the step it had reached before that.
10. "part_already_running": true if any part of this site is in use now, even if the news is
   about expanding it. Finished but not yet in use is false.
   "another_part_being_built": true if part of the site is running and another part is still
   being built.
11. "mw_figures": every number of MW or GW in the article that is about this site, one entry
   each. "mw": the number in MW. "covers": what that number is the size of:
   "phase being built": only the first phase, or the part under construction now
   "running now": only what is in operation now
   "full total": what the whole data center will use or offer, or the only size given for it
   "power plant or generation": what a plant, turbines or on-site generation can produce
   "power from a utility or the grid": power that was secured, requested or supplied
   "other": another site, a total for several sites, or anything else
12. "site_is_in_it": true only if the article says this site is in that county. It is false
   for a county that is nearby or that people come from.

If the article has no data center site, reply with empty lists and "".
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
    """True if the article has this quote.

    "..." may stand for left-out words. Then each piece must be in the article, in order and
    close together, and have at least 3 words.
    """
    quote, text = flatten(quote), flatten(text)
    pieces = [p.strip() for p in re.split(r"\.{3,}|\u2026", quote) if p.strip()]
    if pieces == [quote]:
        return quote in text
    if not pieces or any(len(p.split()) < 3 for p in pieces):
        return False
    for start in (m.start() for m in re.finditer(re.escape(pieces[0]), text)):
        end = start + len(pieces[0])
        for piece in pieces[1:]:
            found = text.find(piece, end, end + MAX_GAP + len(piece))
            if found < 0:
                break
            end = found + len(piece)
        else:
            return True
    return False


def real_part(quote, text):
    """Return the quote, or its pieces of 5 words or more that are in the article, or ""."""
    if quote_in(quote, text):
        return quote
    pieces = [p.strip() for p in re.split(r"\.{3,}|\u2026", quote)]
    return " ... ".join(p for p in pieces if len(p.split()) >= 5 and quote_in(p, text))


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


# Not "a cryptocurrency mining company", which may own other sites, or "moving from Bitcoin mining".
CRYPTO_MINE = re.compile(r"(?<!from )\b(bitcoin|crypto\w*)[\s-]+min(e|es|er|ers|ing)\b"
                         r"(?!\s+(company|firm|business)\b)", re.I)
PARK = re.compile(r"\b(industrial|business) park$", re.I)
ON_HOLD = re.compile(r"\b(on hold|paus(e|ed|ing)|suspend(ed|s)?)\b", re.I)
NUMBER_WORDS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
POWER = re.compile(rf"(\d[\d,]*(?:\.\d+)?|\b(?:{'|'.join(NUMBER_WORDS)}))[\s-]*"
                   r"(MW|megawatts?|GW|gigawatts?)\b", re.I)
# "grow from 30 to 340 MW" gives two exact sizes. "from 200 to 300 MW" alone is a range.
GROWTH = re.compile(r"\b(?:expand|grow|scal|increas|rais|upgrad|doubl)\w*\b[^.;]{0,60}?\bfrom\s+(\d[\d,]*(?:\.\d+)?)"
                    r"(?:[\s-]*(?:MW|megawatts?|GW|gigawatts?))?\s+to\s+(?:about |up to )?$", re.I)
# Words just before or after a size that make it a supply of power, not the size of a data center.
SUPPLY_BEFORE = re.compile(
    r"\b(generat(e|es|ed|ing)|produc(e|es|ed|ing)|secured?)\s+(an?\s+|up to\s+|about\s+|around\s+"
    r"|roughly\s+|some\s+|nearly\s+|additional\s+|estimated\s+)*$"
    r"|\bavailable power\s+(up\s+)?to\s+(some\s+|about\s+)?$", re.I)
SUPPLY_AFTER = re.compile(
    r"^[\s-]*(?:of\s+)?(?:(?!data\b)[\w-]+\s+){0,3}?"
    r"(plants?|power stations?|generation|generators?|turbines?|reactors?|substations?"
    r"|interconnections?|solar|wind farms?|batter(y|ies)|requests?"
    r"|(?:power|energy) (?:proposals?|projects?|deals?|agreements?))\b"
    r"|^\s*(?:of\s+)?(?:(?!data\b)\w+\s+){0,2}from\s+(?:(?:the|a|an|its|local|area)\s+)*(utility|utilities|grid)\b",
    re.I)
PROVIDES = re.compile(r"\b(provid|suppl|deliver)\w*\s+(?:up to\s+|about\s+|around\s+|roughly\s+)?$", re.I)
OF_POWER = re.compile(r"^\s*of\s+(?:[\w-]+\s+)?(power|electricity|energy)\b", re.I)
# Said of a site in use. A building that is finished or ready may still be empty.
IN_USE = re.compile(
    r"\b(operat(es|ed|ing|ional)|in operation|running|runs|online|went live|in use|in service|open(s|ed)?"
    r"|houses|holds|hosts|serves|serving|existing|already ha(s|ve)|launch(es|ed)|is home to)\b", re.I)
# Words right after a size that show it is the data center's own, whatever the model says.
OWN_SIZE = re.compile(r"^[\s-]*(?:of\s+)?(?:critical\s+|total\s+)*(IT|data cent(?:er|re)|comput\w+)\b", re.I)
APPROVAL = re.compile(r"\b(approv\w*|permit\w*|rezon\w*|green-?lit|green light|sign(ed)? off)\b", re.I)
STARTED = re.compile(
    r"\b(construction|building|built|breaks?|broke|broken|ground\w*|underway|under way|began|begun|"
    r"grading|crews?|started|work|open(s|ed)?|operat\w+|running|runs?|online|live|in use|existing|houses)\b", re.I)
UNIT = r"(?:[\s-]*(?:MW|megawatts?|GW|gigawatts?))?"
VAGUE_BEFORE = re.compile(
    r"(\b(at least|less than|fewer than|under|below|more than|over|above|exceed(s|ing)?|no less than|minimum of|between)"
    rf"|\d{UNIT}\s*(to|-|\u2013|\u2014)|\bbetween\b.{{1,30}}\band)\s*$", re.I)
VAGUE_AFTER = re.compile(r"^(\s*(to|-|\u2013|\u2014)\s*\d|\s*\+|\s*or more\b|-plus\b)", re.I)


def number(text):
    text = str(NUMBER_WORDS.get(text.strip().lower(), text))
    try:
        value = float(text.strip().replace(",", ""))
    except ValueError:
        return None
    return round(value, 6) if math.isfinite(value) and value > 0 else None


def is_supply(before, after):
    """True if the words around a size show it is power supplied to a site, not the site's size."""
    return bool(SUPPLY_BEFORE.search(before) or SUPPLY_AFTER.search(after)
                or (PROVIDES.search(before) and OF_POWER.search(after)))


def stated_mw(quote):
    """Return {MW: True if exact, False for "at least 100 MW" or part of a range}.

    Leaves out the size of a power plant or of a power supply.
    """
    found = {}
    for match in POWER.finditer(quote):
        before, after = quote[:match.start()], quote[match.end():]
        if is_supply(before, after):
            continue
        scale = 1000 if match[2].lower().startswith("g") else 1
        size = round((number(match[1]) or 0) * scale, 6)
        grows = GROWTH.search(before)
        if grows:
            found[round((number(grows[1]) or 0) * scale, 6)] = True
        vague = not grows and (VAGUE_BEFORE.search(before) or VAGUE_AFTER.search(after))
        found[size] = found.get(size, True) and not vague
    return found


def growth(quote):
    """Return [(MW now, MW later)] for "grow from 30 to 340 MW"."""
    found = []
    for match in POWER.finditer(quote):
        before = GROWTH.search(quote[:match.start()])
        if before:
            scale = 1000 if match[2].lower().startswith("g") else 1
            found.append((number(before[1]) * scale, (number(match[1]) or 0) * scale))
    return found


def sentences(text):
    return re.split(r"(?<=[.!?])[\"\u201d\u2019]?\s+|\n+", text)


def clean_figures(site, text):
    """Return ([(covers, MW)], reasons any were dropped). MW is None if it is not exact."""
    figures, dropped = [], []
    for figure in site["mw_figures"]:
        covers = figure["covers"]
        if covers in ("power plant or generation", "power from a utility or the grid"):
            sizes = [m for m in POWER.finditer(figure["quote"]) if number(m[1]) == number(figure["mw"])]
            if any(OWN_SIZE.search(figure["quote"][m.end():]) for m in sizes):
                covers = "full total"
        if covers not in ("phase being built", "running now", "full total"):
            continue
        value, stated = number(figure["mw"]), stated_mw(figure["quote"])
        if value and value not in stated and value * 1000 in stated:
            value *= 1000  # the model copied a GW number
        if not quote_in(figure["quote"], text):
            dropped.append(f"mw {figure['mw']!r}: quote is not in the article")
            continue
        if not POWER.search(figure["quote"]):
            # A real sentence, but the wrong one. Use the ones that do give this size.
            stated = {}
            for sentence in sentences(text):
                for mw, exact in stated_mw(sentence).items():
                    stated[mw] = stated.get(mw, True) and exact
            stated = {value: stated[value]} if value in stated else {}
        if not stated:
            dropped.append(f"mw {figure['mw']!r}: no MW in the quote, or it is a power supply")
        else:
            figures.append((covers, value if stated.get(value) else None))
            # The article may say "from 30 to 340 MW" in another sentence than the one quoted.
            figures += [("running now", now) for s in sentences(text)
                        for now, later in growth(s) if later == value]
    return figures, dropped


def pick_capacity(status, figures, another_part_being_built=False):
    """Return the one capacity that matches the status, or "" if none or several do."""
    def sizes(covers):
        return {mw for name, mw in figures if name == covers}

    phase, running, total = sizes("phase being built"), sizes("running now"), sizes("full total")
    if status == "operating":
        match = running or (set() if another_part_being_built else total)
    elif status == "under_construction":
        match = phase or running or total  # nothing runs yet, so "running" is the first phase
    elif status in ("proposed", "cancelled"):
        match = total or phase
    else:
        match = set() if phase or running else total
    if len(match) != 1 or None in match:
        return ""
    return f"{match.pop():.10g}"


def clean_status(site, text):
    """Return (status, reason it was changed or "")."""
    given, running = site["status"], site["part_already_running"]
    if running["answer"] and quote_in(running["quote"], text) and in_use(running["quote"]):
        return "operating", ""
    step = given["step"]
    value = STEPS.get(step, "")
    if not value:
        return "", "" if step in STEPS else f"status {step!r}: not an allowed value"
    quote = real_part(given["quote"], text)
    if not quote:
        return "", f"status {value!r}: quote is not in the article"
    if value == "cancelled" and given["on_hold"] and ON_HOLD.search(text):
        before = STEPS.get(given["step_before_hold"], "")
        before = before if before != "cancelled" else ""
        return before, f"status 'cancelled': on hold, so {before or 'blank'}"
    if value in ("operating", "under_construction") and only_approved(quote):
        return "proposed", f"status {value!r}: the quote only says it was approved"
    return value, ""


def in_use(quote):
    return bool(IN_USE.search(quote))


def only_approved(quote):
    return bool(APPROVAL.search(quote)) and not STARTED.search(quote)


def in_two_counties(county, text):
    """True if a sentence about the site puts it in this county and another one."""
    name = re.escape(county)
    both = re.compile(rf"\bin ((?:[\w.]+ ){{1,3}}and {name}|{name} and (?:[\w.]+ ){{0,2}}[\w.]+) counties\b", re.I)
    return any(both.search(s) and re.search(r"\b(site|data cent(er|re)|campus|project)\b", s, re.I)
               for s in sentences(text))


def clean_county(site, text, shared=None):
    """Return (county, reason it was blanked or ""). shared is the county of every site."""
    given, reason = site["county"], ""
    value = re.sub(r"\s+County$", "", given["value"].strip())
    if value and not quote_in(given["quote"], text):
        value, reason = "", f"county {value!r}: quote is not in the article"
    elif value and not given["site_is_in_it"]:
        value, reason = "", f"county {value!r}: the site is not in it"
    if not value and shared and quote_in(shared["quote"], text):
        value = re.sub(r"\s+County$", "", shared["value"].strip())
        if not re.search(rf"\b{re.escape(value)} (County|Co\.)", shared["quote"], re.I):
            value = ""
    if value and in_two_counties(value, text):
        return "", f"county {value!r}: the site is in two counties"
    return value, "" if value else reason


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


def has_own_section(site, reply, text):
    """True if a section heading names this site's town or project, and not the main site's."""
    def places(s):
        return {flatten(re.sub(r"\s+Township$", "", s[f])) for f in ("town", "project_name")} - {""}

    names = places(site) - set().union(*(places(s) for s in reply["sites"] if s["role"] == MAIN))
    headings = [flatten(h) for h in re.findall(r"^##+\s+(.+)$", text, re.M)]
    return any(re.search(rf"\b{re.escape(n)}\b", h) and re.search(r"\b(data cent(er|re)|campus)", h)
               for n in names for h in headings)


def is_subject(site, reply, text):
    """True if the article is about this site, not only naming it."""
    if has_own_section(site, reply, text):
        return True
    if reply["covers"] == "one site" and any(s["role"] == MAIN for s in reply["sites"]):
        return site["role"] == MAIN
    return site["role"] in (MAIN, IN_TURN)


def partners(one, other, text):
    """True if the article names two companies as a pair, like "Acme and Tovar"."""
    one, other = (re.escape(flatten(s["developer"])) for s in (one, other))
    return bool(re.search(rf"\b({one} (and|&) {other}|{other} (and|&) {one})\b", flatten(text)))


def group_sites(sites, text):
    """Put entries that are one site together: same town, and same developer or partners."""
    groups = []
    for site in sites:
        town, developer = flatten(site["town"]), flatten(site["developer"])
        for group in groups:
            first = group[0]
            if town and developer and first["developer"] and flatten(first["town"]) == town and (
                    flatten(first["developer"]) == developer
                    or not (site["project_name"] and first["project_name"]) and partners(first, site, text)):
                group.append(site)
                break
        else:
            groups.append([site])
    return groups


def is_linked(site, text):
    """False if the article never names this site's developer and town near each other."""
    if site["role"] == MAIN or site["project_name"] or not (site["developer"] and site["town"]):
        return True
    text = flatten(text)
    spots = [[m.start() for m in re.finditer(re.escape(flatten(site[f])), text)]
             for f in ("developer", "town")]
    return any(abs(a - b) <= NEAR for a in spots[0] for b in spots[1])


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
        county, county_reason = clean_county(site, text, reply["shared_county"])
        found, dropped = clean_figures(site, text)
        notes += [r for r in (reason, county_reason) if r] + dropped
        statuses.append(status)
        counties |= {county} - {""}
        figures.append(found)
    # The furthest stage wins, so a site with any part operating is operating.
    status = next((s for s in STATUSES if s in statuses), "")
    # If part runs but the news is about a later step, the total includes what does not run yet.
    building = (any(s["another_part_being_built"] or (s["part_already_running"]["answer"]
                    and STEPS.get(s["status"]["step"]) in ("proposed", "under_construction"))
                    for s in group)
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
    # Web pages leave many lines with only a dash or "#". They only use up the context.
    text = "\n".join(line for line in text.split("\n") if not line.strip() or re.search(r"\w", line))
    url, text = url.strip(), re.sub(r"\n\s*\n+", "\n\n", text).strip()
    if not url.startswith(("http://", "https://")) or not text:
        raise ValueError("needs a URL on the first line, then the article text")
    if len(text) > MAX_CHARS:
        raise ValueError(f"longer than {MAX_CHARS} characters")
    reply = json.loads(ask(instructions(), text))
    sites = [clean_names(s, text) for s in reply["sites"] if is_data_center(s)]
    rows, blanked = [], []
    # Sites the article is not about still help to tell names apart, so they are dropped last.
    for group in group_sites([s for s in sites if is_subject(s, reply, text) and is_linked(s, text)], text):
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
