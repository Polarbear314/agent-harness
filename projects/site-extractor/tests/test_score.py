"""Tests for src/score.py. All rows are made up.

Run from projects/site-extractor/: python3 -m unittest tests.test_score

What src/score.py must provide
------------------------------
A row is a dict of strings with the keys article, url, site, capacity_mw, status, county.
The scored values are capacity_mw, status and county. The site name only pairs up rows.

load_rows(path) -> list of rows
    Reads a CSV file with a header line.

normalize_name(name) -> str
    Lowercase, keeping only letters and digits. "Acme-Wiscasset, Inc." -> "acmewiscassetinc"

score(answers, output, close_names=False) -> dict
    Pairs an output row with an answer row when article is the same and normalize_name(site)
    is the same. Each answer row pairs with at most one output row, first come first served.
    Skips any row where site and all three values are blank (an article with no sites).
    Trims spaces around values. capacity_mw matches as a number, so "100" equals "100.0".
    A capacity that is not a number is wrong, not a crash. Other values must be identical.
    Returns these keys:
      "filled"             values that are not blank in output, paired or not
      "right"              filled values that match the paired answer
      "in_articles"        values that are not blank in answers, paired or not
      "correct_pct"        100 * right / filled, or None if filled is 0
      "found_pct"          100 * right / in_articles, or None if in_articles is 0
      "unmatched_output"   list of (article, site) for output rows with no pair, in order
      "unmatched_answers"  list of (article, site) for answer rows with no pair, in order

      "names_right"        pairs whose names are the same after normalize_name
      "names_filled"       sites in output
      "names_in_articles"  sites in answers
    With close_names, pair_sites also pairs close names. The wrong name then lowers only
    the names numbers.

pair_sites(answers, output, close_names=False) -> dict of output index to answer index
    With close_names, also pairs two sites in one article if every telling word of one name
    is in the other, and neither could pair with any other site. It never looks at the facts.

report(answers, output, holdout, close_names=False) -> dict
    holdout is a list of article names. Returns three score() results:
      "all"        every row
      "set_aside"  only rows whose article is in holdout
      "tuning"     only rows whose article is not in holdout
    Raises ValueError if a holdout name is not an article in answers.

Command: python3 src/score.py answers.csv output.csv holdout.txt
    holdout.txt has one article name per line. Blank lines are ignored.
    Prints these three lines (percentages have one decimal, or n/a for None):
      All articles: correct 3/4 (75.0%), found 3/5 (60.0%)
      Set-aside articles: correct 1/1 (100.0%), found 1/2 (50.0%)
      Tuning articles: correct 2/3 (66.7%), found 2/3 (66.7%)
    "correct" is right/filled and "found" is right/in_articles.
    Then, with close_names, a "Facts, all articles" and a "Site names, all articles" line
    in the same form for each group: all, set-aside, tuning.
    Then one line for each row that has no pair even with close_names, output rows first:
      Not in answers: a1 | Acme Bath
      Not in output: a2 | Beta Works
"""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.score import load_rows, normalize_name, pair_sites, report, score

SCRIPT = Path(__file__).resolve().parent.parent / "src" / "score.py"
COLUMNS = ["article", "url", "site", "capacity_mw", "status", "county"]


def row(article, site="", capacity_mw="", status="", county=""):
    return {"article": article, "url": f"https://example.com/{article}", "site": site,
            "capacity_mw": capacity_mw, "status": status, "county": county}


class NormalizeName(unittest.TestCase):
    def test_ignores_capitals_punctuation_and_spaces(self):
        self.assertEqual(normalize_name("Acme-Wiscasset, Inc."), "acmewiscassetinc")
        self.assertEqual(normalize_name(" ACME Wiscasset Inc "), "acmewiscassetinc")

    def test_keeps_digits(self):
        self.assertNotEqual(normalize_name("Campus 1"), normalize_name("Campus 2"))


class Score(unittest.TestCase):
    def check(self, result, filled, right, in_articles):
        self.assertEqual(
            (result["filled"], result["right"], result["in_articles"]),
            (filled, right, in_articles))

    def test_all_right(self):
        rows = [row("a1", "Acme Bath", "100", "operating", "Lincoln")]
        result = score(rows, rows)
        self.check(result, 3, 3, 3)
        self.assertEqual(result["correct_pct"], 100)
        self.assertEqual(result["found_pct"], 100)
        self.assertEqual(result["unmatched_output"], [])
        self.assertEqual(result["unmatched_answers"], [])

    def test_wrong_value_lowers_both(self):
        result = score([row("a1", "Acme Bath", "100", "operating")],
                       [row("a1", "Acme Bath", "500", "operating")])
        self.check(result, 2, 1, 2)
        self.assertEqual(result["correct_pct"], 50)
        self.assertEqual(result["found_pct"], 50)

    def test_missed_value_lowers_only_found(self):
        result = score([row("a1", "Acme Bath", "100", "operating")],
                       [row("a1", "Acme Bath", "", "operating")])
        self.check(result, 1, 1, 2)
        self.assertEqual(result["correct_pct"], 100)
        self.assertEqual(result["found_pct"], 50)

    def test_value_filled_where_answer_is_blank_is_wrong(self):
        result = score([row("a1", "Acme Bath", "", "operating")],
                       [row("a1", "Acme Bath", "", "operating", "Lincoln")])
        self.check(result, 2, 1, 1)
        self.assertEqual(result["correct_pct"], 50)
        self.assertEqual(result["found_pct"], 100)

    def test_capacity_matches_as_a_number(self):
        result = score([row("a1", "Acme Bath", "100")], [row("a1", "Acme Bath", " 100.0 ")])
        self.check(result, 1, 1, 1)

    def test_capacity_that_is_not_a_number_is_wrong(self):
        result = score([row("a1", "Acme Bath", "100")], [row("a1", "Acme Bath", "100 MW")])
        self.check(result, 1, 0, 1)

    def test_names_pair_despite_capitals_and_punctuation(self):
        result = score([row("a1", "Acme Wiscasset", "100")],
                       [row("a1", "ACME-Wiscasset.", "100")])
        self.check(result, 1, 1, 1)
        self.assertEqual(result["unmatched_output"], [])
        self.assertEqual(result["unmatched_answers"], [])

    def test_unmatched_name_counts_as_wrong_and_missed(self):
        result = score([row("a1", "Acme Bath", "100", "operating")],
                       [row("a1", "Bath Campus", "100")])
        self.check(result, 1, 0, 2)
        self.assertEqual(result["unmatched_output"], [("a1", "Bath Campus")])
        self.assertEqual(result["unmatched_answers"], [("a1", "Acme Bath")])

    def test_same_site_in_another_article_does_not_pair(self):
        result = score([row("a1", "Acme Bath", "100")], [row("a2", "Acme Bath", "100")])
        self.check(result, 1, 0, 1)
        self.assertEqual(result["unmatched_output"], [("a2", "Acme Bath")])

    def test_repeated_output_row_pairs_only_once(self):
        site = row("a1", "Acme Bath", "100")
        result = score([site], [site, dict(site)])
        self.check(result, 2, 1, 1)
        self.assertEqual(result["unmatched_output"], [("a1", "Acme Bath")])

    def test_article_with_no_sites(self):
        result = score([row("a1")], [row("a1")])
        self.check(result, 0, 0, 0)
        self.assertIsNone(result["correct_pct"])
        self.assertIsNone(result["found_pct"])
        self.assertEqual(result["unmatched_output"], [])
        self.assertEqual(result["unmatched_answers"], [])

    def test_site_invented_for_an_article_with_no_sites(self):
        result = score([row("a1")], [row("a1", "Acme Bath", "100")])
        self.check(result, 1, 0, 0)
        self.assertEqual(result["correct_pct"], 0)
        self.assertIsNone(result["found_pct"])
        self.assertEqual(result["unmatched_output"], [("a1", "Acme Bath")])


class CloseNames(unittest.TestCase):
    def pairs(self, answers, output):
        """Names only, so the rows have different facts and pairing cannot use them."""
        found = pair_sites([row("a1", n, "1") for n in answers],
                           [row("a1", n, "2") for n in output], close_names=True)
        return {output[o]: answers[a] for o, a in found.items()}

    def test_pairs_a_longer_and_a_shorter_name(self):
        for answer, output in (("Tovar Bellhaven", "Tovar"),
                               ("Tovar Corp. Heron Lake", "Heron Lake"),
                               ("Tovar Group LLC Bellhaven", "Tovar Group Bellhaven"),
                               ("Tovar Bellhaven", "Tovar and Quillmark Development Bellhaven"),
                               ("Fenwick", "Fenwick Data Center Campus"),
                               ("Project Juniper", "Juniper"),
                               ("O\u2019Dell Orrin", "O'Dell Orrin Campus"),
                               ("Data Quill Orrin", "DataQuill Orrin"),
                               ("DataQuill Orrin", "Data Quill"),
                               ("Acme Bellhaven", "Unnamed Bellhaven")):
            self.assertEqual(self.pairs([answer], [output]), {output: answer})

    def test_does_not_pair_different_names(self):
        for answer, output in (("Tovar Bellhaven", "Tovar Orrin"),
                               ("Tovar Digital Realty Bellhaven", "Tovar Digital Realty Orrin"),
                               ("Tovar North Bellhaven", "Tovar South Bellhaven"),
                               ("Tovar Campus 1", "Tovar Campus 10"),
                               ("Project Marshfern", "Data Fern"),
                               ("Fenwick Campus", "Tovar Bellhaven"),
                               ("Fenwick Data Center", "The Data Center"),
                               ("Tovar Bellhaven", "Quillmark Bellhaven")):
            self.assertEqual(self.pairs([answer], [output]), {}, (answer, output))

    def test_does_not_pair_when_unsure(self):
        two = ["Tovar Bellhaven", "Tovar Orrin"]
        self.assertEqual(self.pairs(two, ["Tovar"]), {})
        self.assertEqual(self.pairs(["Tovar"], two), {})
        # One of the two is already paired exactly, but the short name could still mean it.
        self.assertEqual(self.pairs(two, ["Tovar Orrin", "Tovar"]), {"Tovar Orrin": "Tovar Orrin"})

    def test_exact_name_wins_and_each_site_pairs_once(self):
        self.assertEqual(self.pairs(["Tovar Orrin"], ["Tovar", "Tovar Orrin"]),
                         {"Tovar Orrin": "Tovar Orrin"})
        found = pair_sites([row("a1", "Tovar Orrin")], [row("a1", "Tovar Orrin")] * 2, True)
        self.assertEqual(found, {0: 0})

    def test_other_article_does_not_pair(self):
        self.assertEqual(pair_sites([row("a1", "Tovar Orrin")], [row("a2", "Tovar")], True), {})

    def test_a_close_name_does_not_cost_the_facts(self):
        answers = [row("a1", "Tovar Bellhaven", "40", "operating", "Larch")]
        output = [row("a1", "Tovar", "40", "proposed", "Larch")]
        r = score(answers, output, close_names=True)
        self.assertEqual((r["right"], r["filled"], r["in_articles"]), (2, 3, 3))
        self.assertEqual((r["names_right"], r["names_filled"], r["names_in_articles"]), (0, 1, 1))
        strict = score(answers, output)
        self.assertEqual((strict["right"], strict["filled"], strict["in_articles"]), (0, 3, 3))


ANSWERS = [
    row("a1", "Acme Wiscasset", "100", "operating", "Lincoln"),
    row("a2", "Beta Works", "50"),
    row("a3", "Gamma Park", "", "proposed"),
]
OUTPUT = [
    row("a1", "Acme Wiscasset", "100", "operating"),
    row("a1", "Acme Bath", "20"),
    row("a3", "Gamma Park", "", "proposed"),
]
HOLDOUT = ["a2", "a3"]


class Report(unittest.TestCase):
    def test_separate_numbers_for_each_group(self):
        result = report(ANSWERS, OUTPUT, HOLDOUT)
        counts = {name: (r["right"], r["filled"], r["in_articles"])
                  for name, r in result.items()}
        self.assertEqual(counts, {
            "all": (3, 4, 5), "set_aside": (1, 1, 2), "tuning": (2, 3, 3)})

    def test_unknown_holdout_name_is_an_error(self):
        with self.assertRaises(ValueError):
            report(ANSWERS, OUTPUT, ["a2", "typo"])


class Command(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write_rows(self, name, rows):
        path = self.folder / name
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_load_rows(self):
        path = self.write_rows("answers.csv", ANSWERS)
        self.assertEqual([dict(r) for r in load_rows(path)], ANSWERS)

    def test_prints_the_report(self):
        holdout = self.folder / "holdout.txt"
        holdout.write_text("a2\n\na3\n", encoding="utf-8")
        run = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.write_rows("answers.csv", ANSWERS)),
             str(self.write_rows("output.csv", OUTPUT)), str(holdout)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.splitlines(), [
            "All articles: correct 3/4 (75.0%), found 3/5 (60.0%)",
            "Set-aside articles: correct 1/1 (100.0%), found 1/2 (50.0%)",
            "Tuning articles: correct 2/3 (66.7%), found 2/3 (66.7%)",
            "Facts, all articles: correct 3/4 (75.0%), found 3/5 (60.0%)",
            "Site names, all articles: correct 2/3 (66.7%), found 2/3 (66.7%)",
            "Facts, set-aside articles: correct 1/1 (100.0%), found 1/2 (50.0%)",
            "Site names, set-aside articles: correct 1/1 (100.0%), found 1/2 (50.0%)",
            "Facts, tuning articles: correct 2/3 (66.7%), found 2/3 (66.7%)",
            "Site names, tuning articles: correct 1/2 (50.0%), found 1/1 (100.0%)",
            "Not in answers: a1 | Acme Bath",
            "Not in output: a2 | Beta Works",
        ])


if __name__ == "__main__":
    unittest.main()
