---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: Changed after the final practice run

The owner asked for these after seeing the task 7 results, so they do not change that result.
**The official set-aside result stays 50.0% correct and 42.9% found.** The changes were tested
only with new made-up examples. Articles 08 to 10 were not run or scored again.

- **Scoring:** the scorer now also reports facts and site names separately. For those lines,
  an article with one site in both files is paired even if the names differ. Before, one
  wrong name also lost that site's facts. The strict numbers are still printed first.
- **Quotes:** a quote may start or end with "..." if the rest is in the article and has at
  least 3 words.
- **Site names:** if the model gives no project name, the script looks in the article for a
  capitalized one, like "X Data Center" or "X Campus", before using developer plus town.
  It takes one only if it clearly belongs to that site. Known limit: names that appear
  only in a headline are not found.

## 2026-12-31: One answer corrected by the owner

- **`Brightwell Cassel` is now `Brightwell Systems Cassel` in `answers.csv`.** The answer key
  had shortened the company name. The score on the 7 tuning articles was 19 of 20 before
  the correction and 20 of 20 after, for both percentages.

## 2026-12-31: Chosen by the cloud model while tuning

- **The model answers small questions and the script applies the rules.** It gives the
  project name, developer and town separately, and the script builds the site name. It also
  says what each MW figure measures, whether the site is in the county, and whether the
  site is a data center at all.
- **A description is not a name.** A project name with an ordinary lowercase word, like
  "Acme site in Bath", is replaced by developer plus town. The owner
  kept this rule for the practice run. Known limit: a real name printed with a lowercase
  word, like "the Dunmore campus", is replaced too. Revisit it with real articles.
- **The quote check ignores** capitals, spacing and quote marks.

## 2026-12-31: Practice set first, chosen by the owner

- **Made-up articles for the first run.** The owner asked Claude to supply the 10 articles
  and the answers. Claude invented them and fixed the facts before writing each story, so
  the answers do not depend on a model reading anything. Their URLs start with
  `https://example.com/practice-`.
- **What a good score means:** the scripts work and the model can follow the rules. It does
  not show that it works on real news. For that, the owner replaces the articles,
  `answers.csv` and `holdout.txt` with real ones and fills in the answers by hand.

## 2026-12-31: Chosen by the owner

- **One phase operating, another being built:** status is `operating` and capacity is only
  what is running now. A combined total is left blank, not recorded.
- **Inexact numbers:** "about 100 MW" is recorded as 100. "At least" and "more than" are
  left blank, because the real number is unknown.
- **Power supply:** MW of a plant, substation or grid connection is not the site's capacity,
  unless the article says it is the data center's own capacity or demand.
- **Model:** `qwen3.5:9b` through Ollama.
- **Getting results into DataCenter Lens:** out of scope for now. A person reviews first.

Older choices are in [first decisions](first-decisions.md).
