#!/usr/bin/env python3
"""Score the extractor's rows against the owner's answers.

Usage: python3 src/score.py answers.csv output.csv holdout.txt

"correct" is the share of filled-in values that are right (target: 95%).
"found" is the share of values in the answers that were filled in right (target: 80%).

The first three lines are the strict score: a site whose name is wrong gets no credit for
its facts. The "Facts" and "Site names" lines score the two separately. For those, an
article with one site in both files is paired even if the names differ.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

VALUES = ["capacity_mw", "status", "county"]
GROUPS = [("all", "All"), ("set_aside", "Set-aside"), ("tuning", "Tuning")]


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def normalize_name(name):
    return "".join(c for c in name.lower() if c.isalnum())


def cell(row, column):
    return (row[column] or "").strip()


def key(row):
    return row["article"], normalize_name(row["site"])


def matches(column, answer, value):
    if column == "capacity_mw":
        try:
            return float(answer) == float(value)
        except ValueError:
            return False
    return answer == value


def percent(part, whole):
    return 100 * part / whole if whole else None


def lone_sites(answers, output):
    """Articles with exactly one site in both files."""
    counts = [Counter(r["article"] for r in rows) for rows in (answers, output)]
    return {a for a in counts[0] if counts[0][a] == counts[1][a] == 1}


def score(answers, output, pair_lone_sites=False):
    # A row with nothing but article and url means the article has no sites.
    answers, output = ([r for r in rows if any(cell(r, c) for c in ["site", *VALUES])]
                       for rows in (answers, output))
    lone = lone_sites(answers, output) if pair_lone_sites else set()
    unpaired = list(answers)
    filled = right = names_right = 0
    unmatched_output = []
    for row in output:
        i = next((i for i, a in enumerate(unpaired) if key(a) == key(row)
                  or (a["article"] == row["article"] and row["article"] in lone)), None)
        answer = None if i is None else unpaired.pop(i)
        if answer is None:
            unmatched_output.append((row["article"], row["site"]))
        else:
            names_right += key(answer) == key(row)
        for column in VALUES:
            if cell(row, column):
                filled += 1
                right += answer is not None and matches(
                    column, cell(answer, column), cell(row, column))
    in_articles = sum(bool(cell(a, c)) for a in answers for c in VALUES)
    return {
        "filled": filled, "right": right, "in_articles": in_articles,
        "correct_pct": percent(right, filled), "found_pct": percent(right, in_articles),
        "names_right": names_right, "names_filled": len(output),
        "names_in_articles": len(answers),
        "unmatched_output": unmatched_output,
        "unmatched_answers": [(a["article"], a["site"]) for a in unpaired],
    }


def report(answers, output, holdout, pair_lone_sites=False):
    unknown = set(holdout) - {r["article"] for r in answers}
    if unknown:
        raise ValueError(f"set-aside articles with no answers: {', '.join(sorted(unknown))}")

    def group(inside):
        return score(*([r for r in rows if (r["article"] in holdout) == inside]
                       for rows in (answers, output)), pair_lone_sites)

    return {"all": score(answers, output, pair_lone_sites), "set_aside": group(True), "tuning": group(False)}


def show(value):
    return "n/a" if value is None else f"{value:.1f}%"


def line(label, right, filled, in_articles):
    print(f"{label}: correct {right}/{filled} ({show(percent(right, filled))}), "
          f"found {right}/{in_articles} ({show(percent(right, in_articles))})")


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    holdout = Path(sys.argv[3]).read_text(encoding="utf-8").split("\n")
    given = (load_rows(sys.argv[1]), load_rows(sys.argv[2]),
             [name.strip() for name in holdout if name.strip()])
    result, separate = report(*given), report(*given, pair_lone_sites=True)
    for name, label in GROUPS:
        r = result[name]
        line(f"{label} articles", r["right"], r["filled"], r["in_articles"])
    for name, label in GROUPS:
        r = separate[name]
        line(f"Facts, {label.lower()} articles", r["right"], r["filled"], r["in_articles"])
        line(f"Site names, {label.lower()} articles",
             r["names_right"], r["names_filled"], r["names_in_articles"])
    for article, site in result["all"]["unmatched_output"]:
        print(f"Not in answers: {article} | {site}")
    for article, site in result["all"]["unmatched_answers"]:
        print(f"Not in output: {article} | {site}")


if __name__ == "__main__":
    main()
