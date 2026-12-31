---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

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
