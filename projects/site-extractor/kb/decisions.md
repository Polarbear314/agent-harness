---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: First run on real news

- **Official untuned result:** facts 80.0% correct (16 of 20) and 88.9% found (16 of 18) on
  7 real articles. `qwen3.5:9b`, one run on 2026-12-31. It missed the 95% target and passed
  the 80% one. Later scores on these 7 are tuning scores and do not replace it.
- **Article r05 supports both readings,** `proposed` and `cancelled`. The owner kept the
  answer already in the private key.

## 2026-12-31: Chosen by the owner before any run on real articles

- **The 95% and 80% targets apply to facts only.** Site names and the strict score are
  reported beside them, with no pass mark. No real article had been run when this was
  decided. The practice result was judged on the strict score, and that does not change.
- **No town in the article:** use the developer plus the place it does give, such as a lake,
  business park or county. Before, such a site had no name and its row was dropped.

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

Older choices are in [first decisions](first-decisions.md).
