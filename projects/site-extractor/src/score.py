#!/usr/bin/env python3
"""Score the extractor's rows against the owner's answers.

Usage: python3 src/score.py answers.csv output.csv holdout.txt

"correct" is the share of filled-in values that are right (target: 95%).
"found" is the share of values in the answers that were filled in right (target: 80%).

The first three lines are the strict score: a site whose name is wrong gets no credit for
its facts. The "Facts" and "Site names" lines score the two separately. For those, sites in
the same article with close names are paired too, such as "Acme" and "Acme Wiscasset". Pairing
looks only at names, never at the facts. If more than one pairing is possible, none is made.
"""
import csv
import re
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


# Words that do not tell one site from another.
COMMON = set("""a an and at by co company corp corporation of in inc llc lp ltd near the unnamed
    data center centers centre campus complex facility site project development developers
    group hub park tech technology business industrial township county city town""".split())


def words(name):
    return re.findall(r"[^\W_]+", re.sub("['\u2018\u2019]", "", name.lower()))


def close(one, other):
    """True if every word of one name that tells sites apart is in the other."""
    def inside(short, long):
        # "Data Quill" and "DataQuill" are the same, so neighbors are also tried joined up.
        pairs = list(zip(short, short[1:]))
        there = set(long) | {a + b for a, b in zip(long, long[1:])}
        telling = [w for w in short if w not in COMMON]
        return bool(telling) and all(
            w in there or any(w in pair and "".join(pair) in long for pair in pairs)
            for w in telling)

    one, other = words(one), words(other)
    return inside(one, other) or inside(other, one)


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


def pair_sites(answers, output, close_names=False):
    """Return {output index: answer index}. Each site is paired at most once."""
    pairs, unpaired = {}, list(range(len(answers)))
    for o, row in enumerate(output):
        a = next((a for a in unpaired if key(answers[a]) == key(row)), None)
        if a is not None:
            pairs[o] = a
            unpaired.remove(a)
    if not close_names:
        return pairs
    # Sites already paired still count as possible matches, so a name that could mean two
    # sites is left unpaired.
    fits = [(o, a) for o, row in enumerate(output) for a, answer in enumerate(answers)
            if row["article"] == answer["article"] and close(row["site"], answer["site"])]
    outputs, answered = Counter(o for o, _ in fits), Counter(a for _, a in fits)
    for o, a in fits:
        if o not in pairs and a in unpaired and outputs[o] == answered[a] == 1:
            pairs[o] = a
    return pairs


def score(answers, output, close_names=False):
    # A row with nothing but article and url means the article has no sites.
    answers, output = ([r for r in rows if any(cell(r, c) for c in ["site", *VALUES])]
                       for rows in (answers, output))
    pairs = pair_sites(answers, output, close_names)
    filled = right = names_right = 0
    unmatched_output = []
    for o, row in enumerate(output):
        answer = answers[pairs[o]] if o in pairs else None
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
        "unmatched_answers": [(r["article"], r["site"]) for a, r in enumerate(answers)
                              if a not in pairs.values()],
    }


def report(answers, output, holdout, close_names=False):
    unknown = set(holdout) - {r["article"] for r in answers}
    if unknown:
        raise ValueError(f"set-aside articles with no answers: {', '.join(sorted(unknown))}")

    def group(inside):
        return score(*([r for r in rows if (r["article"] in holdout) == inside]
                       for rows in (answers, output)), close_names)

    return {"all": score(answers, output, close_names), "set_aside": group(True), "tuning": group(False)}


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
    result, separate = report(*given), report(*given, close_names=True)
    for name, label in GROUPS:
        r = result[name]
        line(f"{label} articles", r["right"], r["filled"], r["in_articles"])
    for name, label in GROUPS:
        r = separate[name]
        line(f"Facts, {label.lower()} articles", r["right"], r["filled"], r["in_articles"])
        line(f"Site names, {label.lower()} articles",
             r["names_right"], r["names_filled"], r["names_in_articles"])
    # Sites that still have no pair after close names are paired.
    for article, site in separate["all"]["unmatched_output"]:
        print(f"Not in answers: {article} | {site}")
    for article, site in separate["all"]["unmatched_answers"]:
        print(f"Not in output: {article} | {site}")


if __name__ == "__main__":
    main()
