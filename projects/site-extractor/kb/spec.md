---
type: "Reference"
title: "Site Extractor spec"
description: "Who it is for, what done looks like, what is out of scope."
tags: ["spec"]
timestamp: "2026-12-31"
---

# Spec

## Who it is for

The owner of DataCenter Lens, who needs data center facts from public news articles.
The local model `qwen3.5:9b`, run through Ollama, does the extraction.
A person reviews the output before anyone uses it.

## What it does

Reads article text files from a private folder outside this repo. Writes one row for each
site the article is about, not for background sites, with the columns `article,url,site,capacity_mw,status,county`. The
[extraction rules](extraction-rules.md) define every field.

## What done looks like

Scored against `answers.csv`, which the owner fills in by hand from 10 articles:

- At least 95% of the facts the model fills in match the owner's answers.
- At least 80% of the facts that are in the articles get filled in correctly.
- Both numbers are reported for all 10 articles, and separately for the 3 set aside.
- Both targets apply to facts only: capacity, status and county. These are the scorer's
  "Facts" lines. Site names and the strict score are reported beside them, with no pass
  mark. In the strict score, a wrong site name also loses that site's facts.
- Site names are compared ignoring capital letters and punctuation. For the "Facts" lines,
  close names are paired too, using names only. Names with no pair are listed for the owner.
- No article text is in the repo.

The owner picks the 3 set-aside articles and lists them in `holdout.txt` before any tuning
starts. Their numbers are reported, but the owner has not set a separate target for them.

## Out of scope

- Guessing or calculating a value the article does not state
- The statuses `rumored` and `unknown`
- Company-wide and statewide totals
- Bitcoin and other cryptocurrency mining sites
- Downloading articles. The owner saves them by hand.
- Getting results into DataCenter Lens, for now

## Tasks that repeat

- Run the extractor on a folder of new articles.
- Score the model again after any change to the rules, prompt or model.

How often new articles arrive is not known yet. No current task depends on it.
