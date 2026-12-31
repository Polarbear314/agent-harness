"""Tests for src/extract.py. Articles and model replies are made up.

Run from projects/site-extractor/: python3 -m unittest tests.test_extract
"""
import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.extract import REPO, extract, facility_names, instructions, quote_in, run

ARTICLE = """https://example.com/a1
Acme has begun building the 100 MW first phase of its Wiscasset data center.
The site is in Lincoln County, and officials call it \u201ca big step.\u201d
"""


def fact(value="", quote="", **extra):
    return {"value": value, "quote": quote, **extra}


def capacity(value="", quote="100 MW", measures="this data center"):
    return fact(value, quote, measures=measures)


def county(value="", quote="in Lincoln County", site_is_in_it=True):
    return fact(value, quote, site_is_in_it=site_is_in_it)


def site(town="Wiscasset", project_name="", developer="Acme",
         status=None, capacity_mw=None, county_=None, kind="data center", place=""):
    return {"kind": kind, "project_name": project_name, "developer": developer, "town": town, "place": place,
            "status": status or fact(), "capacity_mw": capacity_mw or capacity(),
            "county": county_ or county()}


BUILDING = fact("under_construction", "has begun building")


def fake(*sites):
    listed = [f"{s['developer']} {s['town']}" for s in sites]
    return lambda system, text: json.dumps({"data_centers": listed, "sites": list(sites)})


class Extract(unittest.TestCase):
    def rows(self, *sites):
        return extract("a1", ARTICLE, fake(*sites))[0]

    def test_keeps_values_with_a_real_quote(self):
        rows, _, blanked = extract("a1", ARTICLE, fake(site(
            capacity_mw=capacity("100", "the 100 MW first phase"), status=BUILDING,
            county_=county("Lincoln"))))
        self.assertEqual(rows, [{
            "article": "a1", "url": "https://example.com/a1", "site": "Acme Wiscasset",
            "capacity_mw": "100", "status": "under_construction", "county": "Lincoln"}])
        self.assertEqual(blanked, [])

    def test_blanks_a_value_whose_quote_is_not_in_the_article(self):
        rows, _, blanked = extract("a1", ARTICLE, fake(site(
            status=BUILDING, county_=county("York", "in York County"))))
        self.assertEqual(rows[0]["county"], "")
        self.assertEqual(len(blanked), 1)

    def test_blanks_a_value_with_no_quote(self):
        self.assertEqual(self.rows(site(status=BUILDING, county_=county("Lincoln", "")))[0]["county"], "")

    def test_quote_may_differ_in_spacing_capitals_and_quote_marks(self):
        quote = "Wiscasset data center. the site is in Lincoln County, and officials call it \"a big"
        self.assertEqual(self.rows(site(county_=county("Lincoln", quote)))[0]["county"], "Lincoln")

    def test_blanks_a_status_not_on_the_list(self):
        for value in ("rumored", "unknown", "Operating"):
            rows = self.rows(site(capacity_mw=capacity("100"),
                                  status=fact(value, "has begun building")))
            self.assertEqual(rows[0]["status"], "", value)

    def test_blanks_a_capacity_that_is_not_a_number(self):
        for value in ("100 MW", "200-300", "nan", "inf", "0", "-5"):
            rows = self.rows(site(status=BUILDING, capacity_mw=capacity(value)))
            self.assertEqual(rows[0]["capacity_mw"], "", value)

    def test_writes_capacity_as_a_plain_number(self):
        for value, wanted in (("1,200", "1200"), ("100.0", "100"), ("4.5", "4.5")):
            rows = self.rows(site(capacity_mw=capacity(value)))
            self.assertEqual(rows[0]["capacity_mw"], wanted)

    def test_blanks_a_capacity_that_measures_something_else(self):
        for measures in ("power plant or grid", "several sites", "nothing"):
            rows = self.rows(site(status=BUILDING, capacity_mw=capacity("100", measures=measures)))
            self.assertEqual(rows[0]["capacity_mw"], "", measures)

    def test_blanks_a_county_the_site_is_not_in(self):
        rows = self.rows(site(status=BUILDING, county_=county("Lincoln", site_is_in_it=False)))
        self.assertEqual(rows[0]["county"], "")

    def test_drops_a_power_plant(self):
        self.assertEqual(self.rows(site(status=BUILDING, kind="power plant"))[0]["site"], "")

    def test_site_name_rule(self):
        for wanted, given in (
                ("Lincoln County", {"project_name": "Lincoln County"}),
                ("Acme Wiscasset", {}),
                ("Unnamed Wiscasset", {"developer": ""}),
                ("Acme Wiscasset", {"project_name": "Not In Article"}),
                ("Acme Wiscasset", {"project_name": "Wiscasset data center"}),
                ("", {"town": "Bath"})):
            self.assertEqual(self.rows(site(status=BUILDING, **given))[0]["site"], wanted)

    def test_drops_a_site_with_no_facts_left(self):
        rows = self.rows(site(status=BUILDING), site("Lincoln"))
        self.assertEqual([r["site"] for r in rows], ["Acme Wiscasset"])

    def test_article_with_no_sites_gets_one_row(self):
        self.assertEqual(self.rows(), [{
            "article": "a1", "url": "https://example.com/a1", "site": "",
            "capacity_mw": "", "status": "", "county": ""}])

    def test_model_gets_the_rules_and_not_the_url(self):
        seen = []
        extract("a1", ARTICLE, lambda system, text: seen.append((system, text)) or 
                '{"data_centers": [], "sites": []}')
        self.assertIn("# Extraction rules", seen[0][0])
        self.assertNotIn("timestamp:", instructions())
        self.assertNotIn("example.com", seen[0][1])


class Quotes(unittest.TestCase):
    TEXT = "Tovar filed plans with the Larch County clerk on Monday, and the plans show six halls."

    def test_accepts_dots_at_either_end(self):
        for quote in ("Tovar filed plans with the Larch County clerk...",
                      "...with the Larch County clerk on Monday",
                      "\u2026 the plans show six halls \u2026",
                      "\"...the plans show six halls\""):
            self.assertTrue(quote_in(quote, self.TEXT), quote)

    def test_rejects_dots_with_missing_text_or_under_three_words(self):
        for quote in ("...", "\u2026", "", "Larch County...", "...six halls...",
                      "Tovar filed plans with the Birch County clerk...",
                      "Tovar filed plans ... show six halls"):
            self.assertFalse(quote_in(quote, self.TEXT), quote)

    def test_short_quote_without_dots_still_works(self):
        self.assertTrue(quote_in("Larch County", self.TEXT))


class FacilityNames(unittest.TestCase):
    def name(self, text, *sites, listed=None):
        listed = listed or [f"{s['developer']} {s['town']}" for s in sites]
        reply = json.dumps({"data_centers": listed, "sites": list(sites)})
        rows, _, _ = extract("a1", "https://example.com/a1\n" + text, lambda *_: reply)
        return [r["site"] for r in rows]

    def tovar(self, town="Bellhaven", project_name=""):
        return site(town, project_name, "Tovar", status=fact("operating", "is running"))

    def test_finds_names_in_text(self):
        for text, wanted in (
                ("Staff at the Fenwick Data Center cheered.", ["Fenwick Data Center"]),
                ("Tovar's Orrin Vale Campus is full.", ["Orrin Vale Campus"]),
                ("The Tovar Fenwick Campus grew. Fenwick Campus is full.", ["Fenwick Campus"]),
                ("It left Orrin. St. Fenwick Campus is full.", ["St. Fenwick Campus"]),
                ("The Data Center is full. Tovar's Campus is too.", []),
                ("Tovar runs a data center and a campus in Bellhaven.", []),
                ("It is next to the Bellhaven College Campus.", []),
                ("Tovar Opens Huge Fenwick Data Center\n\nIt is running.", [])):
            self.assertEqual(facility_names(text), wanted, text)

    def test_used_before_developer_plus_town(self):
        text = "The Tovar Data Center in Bellhaven is running."
        self.assertEqual(self.name(text, self.tovar()), ["Tovar Data Center"])
        self.assertEqual(self.name(text, self.tovar(project_name="Tovar site")), ["Tovar Data Center"])

    def test_name_the_model_listed_for_the_only_site(self):
        text = "Tovar's Fenwick Campus is running in Bellhaven."
        self.assertEqual(self.name(text, self.tovar(), listed=["Fenwick Campus"]), ["Fenwick Campus"])

    def test_a_different_sites_name_is_not_used(self):
        text = "Tovar is running in Bellhaven. Its Fenwick Campus is running in Orrin."
        both = [self.tovar(), self.tovar("Orrin", "Fenwick Campus")]
        self.assertEqual(self.name(text, *both), ["Tovar Bellhaven", "Fenwick Campus"])
        # The model listed the other site but gave no entry for it.
        self.assertEqual(self.name(text, self.tovar(), listed=["Tovar Bellhaven", "Fenwick Campus"]),
                         ["Tovar Bellhaven"])

    def test_place_is_used_only_when_there_is_no_town(self):
        text = "Tovar is running by Heron Lake in Larch County, near Bellhaven."
        for town, place, wanted in (("", "Heron Lake", "Tovar Heron Lake"),
                                    ("", "Larch County", "Tovar Larch County"),
                                    ("Bellhaven", "Heron Lake", "Tovar Bellhaven"),
                                    ("Not There", "Heron Lake", "Tovar Heron Lake"),
                                    ("", "Swan Lake", "")):
            given = {**self.tovar(town), "place": place}
            self.assertEqual(self.name(text, given), [wanted])

    def test_confirmed_county_is_the_last_resort(self):
        text = "Tovar is running a data center in Larch County."
        given = self.tovar("")
        given["county"] = county("Larch", "in Larch County")
        self.assertEqual(self.name(text, given), ["Tovar Larch County"])
        given["county"]["site_is_in_it"] = False
        self.assertEqual(self.name(text, given), [""])

    def test_falls_back_when_no_facility_is_named(self):
        self.assertEqual(self.name("Tovar is running in Bellhaven.", self.tovar()),
                         ["Tovar Bellhaven"])


class Run(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.articles = Path(folder.name) / "in"
        self.output = Path(folder.name) / "out"
        self.articles.mkdir()

    def go(self, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return run(*args, **kwargs)

    def test_writes_the_csv_and_skips_set_aside_articles(self):
        for name in ("a1.txt", "a2.txt", "README.md"):
            (self.articles / name).write_text(ARTICLE, encoding="utf-8")
        (self.articles / "a2.txt").chmod(0)  # opening it would fail
        self.assertEqual(self.go(self.articles, self.output, {"a2"}, fake(site(status=BUILDING))), [])
        with open(self.output / "output.csv", newline="", encoding="utf-8") as f:
            self.assertEqual([r["article"] for r in csv.DictReader(f)], ["a1"])
        self.assertTrue((self.output / "raw" / "a1.json").is_file())

    def test_reports_a_bad_reply_and_carries_on(self):
        for name in ("a1.txt", "a2.txt"):
            (self.articles / name).write_text(ARTICLE + name, encoding="utf-8")
        good = fake(site(status=BUILDING))
        ask = lambda system, text: "not json" if "a1" in text else good(system, text)
        self.assertEqual(self.go(self.articles, self.output, set(), ask), ["a1"])

    def test_refuses_folders_inside_the_repo(self):
        (self.articles / "a1.txt").write_text(ARTICLE, encoding="utf-8")
        inside = REPO / "projects" / "site-extractor" / "out"
        with self.assertRaises(ValueError):
            self.go(self.articles, inside, set(), fake())
        with self.assertRaises(ValueError):
            self.go(inside, self.output, set(), fake())
        link = Path(self.articles.parent) / "link"
        link.symlink_to(REPO)
        with self.assertRaises(ValueError):
            self.go(self.articles, link / "out", set(), fake())
        self.assertFalse(inside.exists())


if __name__ == "__main__":
    unittest.main()
