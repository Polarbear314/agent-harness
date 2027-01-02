---
type: "Reference"
title: "Site Extractor version 2 results"
description: "Version 2 on 30 new articles: 84.6% of facts correct, which misses the target, and 85.9% found, which meets it."
tags: ["verification", "models"]
timestamp: "2027-01-01"
---

# Version 2 results

Version 2 reports only the site or sites an article is about. That is a narrower task than
version 1 had, so do not compare these scores with the published 68.0%. The plan and tuning
rounds are in [decisions](decisions.md). The earlier run on 10 held-back articles is in
[held-back run](version-2-held-back.md).

## Final test: correct missed its target, found met it

The frozen version, commit `2549e16`, ran once on 30 new articles on 2026-12-31. All 30
finished, in 18 minutes 16 seconds. The [plan](version-2-final-plan.md) was written first.

| Facts | Target | Result | Met? |
|---|---|---|---|
| Correct | 95% | 84.6% (55 of 65) | **No** |
| Found | 80% | 85.9% (55 of 64) | **Yes** |

- **Lower bound for correct:** 75.3% (one-sided 95%, exact). Facts from the same article are
  not independent, so the true uncertainty is larger.
- **Strict score:** 78.5% correct (51 of 65) and 79.7% found (51 of 64).
- **Site names:** 80.0% correct and found (24 of 30).
- **Scope:** articles mainly about one project. This says nothing about roundups, which are a
  known weakness.
- **Answers:** drafted by AI. The owner reports checking all 30 sites by hand.

### Paired by hand, after scoring

The official result stays 84.6% correct (55 of 65) and 85.9% found (55 of 64).

- **Why:** the scorer could not pair three sites whose names were written differently, so 6
  right facts counted as wrong. Every article had exactly one site in both files, so an AI
  assistant paired them by hand after scoring.
- **Result:** 93.8% correct (61 of 65, lower bound 86.5%) and 95.3% found (61 of 64). The 95%
  correct target is missed either way.
- **By field:** status 30 of 30. County 16 of 16 filled in, with 2 left blank. Capacity 15 of
  19. All four wrong facts are capacity figures.

### Plan: version 1 on the same articles, written before running it

- Version 1 at commit `0a55bd9`, unchanged, runs once on the same 30 articles.
- Same answers and definition, and the same version 2 scorer.
- Sites will also be paired by hand, from names only.

### Result: version 1 on the same 30 articles

| Facts | Correct | Found |
|---|---|---|
| Version 1, scorer's own pairing | 44.1% (52 of 118) | 81.2% (52 of 64) |
| Version 2, scorer's own pairing | 84.6% (55 of 65) | 85.9% (55 of 64) |
| Version 1, paired by hand | 52.5% (62 of 118) | 96.9% (62 of 64) |
| Version 2, paired by hand | 93.8% (61 of 65) | 95.3% (61 of 64) |

- **Extra sites:** version 1 listed 29, version 2 none.
- **Where the gain came from:** on the sites that matched, version 1 was already 89.9% correct
  (62 of 69). So most of the gain is from leaving out background sites, not from reading better.
- **Only on version 2's task:** version 1 was built to list background sites.
- An AI assistant did the hand pairing, from names only.
