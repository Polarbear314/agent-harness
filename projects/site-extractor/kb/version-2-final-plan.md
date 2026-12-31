---
type: "Decision"
title: "Site Extractor version 2 final test plan"
description: "Why the held-back run missed sites, and the plan for the final test, both written before running it."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Version 2 final test plan

Written on 2026-12-31, before the run. Results go in [version 2 results](version-2-results.md).

## Why sites were missed in the held-back run

- **One of the 10 articles was a roundup of 9 sites.** The model labeled it as covering one
  site, so 8 were dropped.
- **The 10 articles are now used up.** The owner's assistant found this by opening the
  held-back output.
- **Without that article:** 94.1% correct (16 of 17) and 88.9% found (16 of 18). This split was
  made after seeing the result, so the official held-back score stays 95.0% and 48.7%.

## Plan

- **Frozen:** the tool, prompt, rules and scorer stay as they are in commit `2549e16`,
  whatever the score.
- **One run** on 30 new articles: 30 sites, 64 facts. No tuning on these articles before or
  after scoring. If an article fails, it is not rerun, and its facts count as not found.
- **Targets, for facts:** 95% correct, 80% found.
- **Main score:** the scorer's "Facts, all articles" line.
- **Also reported:** the strict score, site names, and the one-sided 95% exact lower bound.

## Scope

- **Mainly one project each.** The articles were chosen to be mainly about one project.
  Roundups and trend pieces were left out when the set was chosen, before the held-back run.
  So the result says nothing about roundups, which are a known weakness.
- **One more article was left out** before the run, because it is over the tool's 30,000
  character limit.
- **Two of the 30 articles** cover the same site at different times.

## Answers

- Drafted by AI and locked before the tool was frozen.
- The owner reports checking all 30 sites against the articles by hand, and corrected two MW
  values before the lock.
- SHA-256: `687f52b8df97d64b4855e6989f48a5619e959bd070c2fa4fd166f8ce49c3a8ce`
