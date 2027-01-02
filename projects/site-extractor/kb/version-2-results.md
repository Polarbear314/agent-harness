---
type: "Reference"
title: "Site Extractor version 2 results"
description: "Version 2 on 30 new articles: 84.6% of facts correct, which misses the target, and 85.9% found, which meets it."
tags: ["verification", "models"]
timestamp: "2026-12-31"
---

# Version 2 results

Version 2 reports only the site or sites an article is about. That is a narrower task than
version 1 had, so do not compare these scores with the published 68.0%. The plan and tuning
rounds are in [decisions](decisions.md).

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
  right facts counted as wrong. Every article had exactly one site in both files, so the
  owner's assistant paired them by hand after scoring.
- **Result:** 93.8% correct (61 of 65, lower bound 86.5%) and 95.3% found (61 of 64). The 95%
  correct target is missed either way.
- **By field:** status 30 of 30. County 16 of 16 filled in, with 2 left blank. Capacity 15 of
  19. All four wrong facts are capacity figures.

### Plan: version 1 on the same articles, written before running it

- Version 1 at commit `0a55bd9`, unchanged, runs once on the same 30 articles.
- Same answers and definition, and the same version 2 scorer.
- Sites will also be paired by hand, from names only.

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

## Made-up practice set

100% correct (23 of 23) and 85.2% found (23 of 27). Three of the 4 missed facts belong to a
comparison site that version 2 is meant to skip. The other is a county the model left out.
