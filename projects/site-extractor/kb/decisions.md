---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: One answer corrected by the owner, before the final run

- **`Brightwell Cassel` is now `Brightwell Systems Cassel` in `answers.csv`.** The answer key
  had shortened the company name. The score on the 7 tuning articles was 19 of 20 before
  the correction and 20 of 20 after, for both percentages. The model's output did not change.

## 2026-12-31: Chosen by the cloud model while tuning

- **The model answers small questions and the script applies the rules.** It gives the
  project name, developer and town separately, and the script builds the site name. It also
  says what each MW figure measures, whether the site is in the county, and whether the
  site is a data center at all. Rewording the rules page alone did not fix these mistakes.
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

## 2026-12-30: Chosen by the owner

- **Blanks over wrong values.** Not equal weight for both. A filled-in value must be
  one the owner can trust.
- **DataCenter Lens status values,** without `rumored` and `unknown`. Not a new list.
- **Capacity matches the status.** Not always the full build-out.
- **Articles in a private folder.** Not fetched from the web. This repo is public.
- **One row per site with at least one fact.** Not every site named.

## 2026-12-30: Proposed by the cloud model, confirmed by the owner on 2026-12-31

- **Article files:** one `.txt` per article. The first line is the URL and the rest is
  the text. The `article` column is the file name without `.txt`.
- **No sites in an article:** one row with only `article` and `url`, to show it was read.
- **County:** written without the word "County", so scores do not depend on it.
- **What counts as a value:** capacity, status and county. Site names only pair up rows.
- **The 80%:** counts correct values only. A wrong value does not count as filled in.
- **Unmatched names:** values in an unmatched model row count as wrong, and values in an
  unmatched answer row count as missed, until the owner checks the names.
- **Set-aside list:** `holdout.txt`, one article name per line.
- **Quotes as proof:** the model gives a short quote for each value. The script blanks any
  value whose quote is not in the article. Quotes are article text, so they are saved
  only outside the repo.
