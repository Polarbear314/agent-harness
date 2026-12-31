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

from src.extract import REPO, extract, instructions, run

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
         status=None, capacity_mw=None, county_=None, kind="data center"):
    return {"kind": kind, "project_name": project_name, "developer": developer, "town": town,
            "status": status or fact(), "capacity_mw": capacity_mw or capacity(),
            "county": county_ or county()}


BUILDING = fact("under_construction", "has begun building")


def fake(*sites):
    return lambda system, text: json.dumps({"sites": list(sites)})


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
        extract("a1", ARTICLE, lambda system, text: seen.append((system, text)) or '{"sites": []}')
        self.assertIn("# Extraction rules", seen[0][0])
        self.assertNotIn("timestamp:", instructions())
        self.assertNotIn("example.com", seen[0][1])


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
