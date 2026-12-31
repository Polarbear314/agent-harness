---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: Plan for a test on 32 new real articles, written before running it

- **One run of the frozen version,** commit `238d7ee`, on 32 new articles: 85 sites, 158
  facts. No tuning afterwards on these articles. Report whatever comes out.
- **Targets are for facts:** 95% correct, 80% found.
- **Main score:** facts, after pairing each output site with the answer for the same real
  site. Pairing uses only article and site names, with the facts hidden. Facts on a site that
  pairs with no answer count as wrong. Each site is paired at most once.
- **Also report:** the scorer's strict score, site names, the main site of each article versus
  other sites, and Data Center Dynamics articles versus all others.
- **Uncertainty:** report the one-sided 95% exact binomial lower bound for facts correct. Facts
  from the same article are not fully independent, so the true uncertainty is larger.
- **Answers:** drafted by one AI and checked by another before the tool ran. The owner checks a
  random sample of 20 sites by hand, and that result is reported too.
- **Missing article:** one more article could not be downloaded.
- **SHA-256 of the locked answers:**
  `170a2b520cdf338d858cdca4d1878700c2c6b0c76ae125b537d5eaac87a226f6`

## 2026-12-31: Bitcoin mining is out, chosen by the owner

- **Skip Bitcoin and other crypto mining sites.** The owner left one out of the answer key
  before the final test, but the rules did not say so until now. Claude listed that site
  in the final test and qwen did not. If it counted, qwen's found score on the 3 set-aside
  articles would be 7 of 9 (77.8%), below the 80% target. The official 7 of 7 stands.
- **The script checks this too.** On a made-up article about a mine, the rule alone did not
  work. The script now skips a site if its own quotes describe crypto mining.
- **Not tested on real news.** This changed the prompt and code after the final test.

## 2026-12-31: Plan for the final test, written before running it

- **Frozen:** the prompt, rules and code stay as they are in commit `84549ea`, whatever the
  results are.
- **Local model:** `qwen3.5:9b` runs three times on the set-aside articles r02, r03 and r09.
  All three runs are reported. The headline is the total across the three.
- **Small test:** they hold only 7 facts, so one mistake moves a run by about 14 points.
- **Results:** in [final test](final-test.md), added afterwards.
- **Comparison:** Claude runs once on all 10 real articles with the same prompt, rules and
  script checks. The prompt was tuned for qwen, not for Claude.

Older choices are in [real news tuning decisions](tuning-decisions.md),
[practice run decisions](practice-decisions.md) and
[first decisions](first-decisions.md).
