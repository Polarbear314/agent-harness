---
type: "Reference"
title: "Site Extractor version 2 results"
description: "Version 2 on 10 held-back articles: 95.0% of facts correct, but only 48.7% found."
tags: ["verification", "models"]
timestamp: "2026-12-31"
---

# Version 2 results

Version 2 reports only the site or sites an article is about. That is a narrower task than
version 1 had, so do not compare these scores with the published 68.0%. The plan and tuning
rounds are in [decisions](decisions.md).

## Held-back articles: found missed its target

Frozen at commit `2549e16`, then run once on 10 articles kept out of tuning.

| | Target | 22 tuning articles | 10 held-back articles | Held-back target met? |
|---|---|---|---|---|
| Facts correct | 95% | 94.1% (64 of 68) | 95.0% (19 of 20) | Yes, only just |
| Facts found | 80% | 95.5% (64 of 67) | 48.7% (19 of 39) | No |
| Site names correct | none | 83.3% (25 of 30) | 70.0% (7 of 10) | |
| Strict score, correct | none | 80.9% (55 of 68) | 75.0% (15 of 20) | |
| Strict score, found | none | 82.1% (55 of 67) | 38.5% (15 of 39) | |

- **The found score did not carry over.** The tuning result was too good. The tool gave 10
  sites where the answers have 18.
- **Why:** mostly one roundup of 9 sites that the model took for an article about one site. See
  [the final test plan](version-2-final-plan.md), written after this run.
- **20 facts is few.** The one-sided 95% lower bound for correct is 78.4%.
- **The answers are AI-checked, not human-verified.**
- **The real test** is still a later run on new articles.

## Made-up practice set

100% correct (23 of 23) and 85.2% found (23 of 27). Three of the 4 missed facts belong to a
comparison site that version 2 is meant to skip. The other is a county the model left out.
