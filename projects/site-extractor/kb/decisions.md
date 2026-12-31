---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: Plan for version 2, written before changing anything

- **New definition, chosen by the owner:** report only the site or sites the article is about.
  Skip a site mentioned only as background, a comparison, or another project of the same
  company. In a roundup, every site it reports on counts.
- **Not comparable with the published 68.0%.** This is a narrower task, so new scores must
  not be set beside that one.
- **Fair comparison:** the old version scores 53.3% correct (80 of 150) and 75.5% found (80 of
  106) on the new definition.
- **Tuning:** on 22 of the 32 used articles, for at most three rounds. Then one run on the
  10 held-back articles, to catch overfitting. Nothing changes after that run.
- **The real test** is a later run on new articles.
- **Targets stay** 95% correct and 80% found, on facts.
- **Three fixes:** only sites the article is about; approved or permitted means proposed; power
  supply is never the site's capacity.

## 2026-12-31: Final test of version 2, planned before running it

One run of the frozen version on 30 new articles, mainly about one project each. The plan is in
[version 2 final test plan](version-2-final-plan.md).

## 2026-12-31: Version 2 tuning rounds

Scored on the 22 tuning articles, so these are not a fair test of new articles. All rows use
the version 2 answers and the scorer's "Facts" lines.

| Version | Correct | Found |
|---|---|---|
| Version 1 output | 52.7% (48 of 91) | 71.6% (48 of 67) |
| Round 1, `89c679c` | 92.9% (52 of 56) | 77.6% (52 of 67) |
| Round 2, `83d6897` | 87.1% (61 of 70) | 91.0% (61 of 67) |
| **Round 3, `505d4cb`, kept** | 94.1% (64 of 68) | 95.5% (64 of 67) |

- **After round 1:** a quote may use "..." between pieces that are close together in the
  article. Finished but not in use is not `operating`. A background site with its own section
  heading counts. The person behind a project is asked for apart from the company.
- **After round 2, script only, same prompt:** a joined quote counts if one piece of 5 words or
  more is real. Two companies named as a pair in one town are one site. A company and a town
  never named near each other are dropped. If part runs and the news is a plan, the total is
  left blank.
- **Round 3 is frozen.** Correct is just below the 95% target, even on articles used for tuning.
  The held-back run is in [version 2 results](version-2-results.md).

## 2026-12-31: Bitcoin mining is out, chosen by the owner

- **Skip Bitcoin and other crypto mining sites.** The owner left one out of the answer key
  before the final test, but the rules did not say so until now. Claude listed that site
  in the final test and qwen did not. If it counted, qwen's found score on the 3 set-aside
  articles would be 7 of 9 (77.8%), below the 80% target. The official 7 of 7 stands.
- **The script checks this too.** On a made-up article about a mine, the rule alone did not
  work. The script now skips a site if its own quotes describe crypto mining.
- **Not tested on real news.** This changed the prompt and code after the final test.

Older choices are in [the 32-article plan](new-articles-plan.md),
[real news tuning decisions](tuning-decisions.md),
[practice run decisions](practice-decisions.md) and
[first decisions](first-decisions.md).
