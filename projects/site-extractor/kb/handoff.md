---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2027-01-01"
---

# Handoff

## Where things stand

**Version 2 is the current version.** It reports only the site or sites an article is about.
Facts from `qwen3.5:9b`, in one run on 30 new articles:

| Pairing of sites | Correct (target 95%) | Found (target 80%) |
|---|---|---|
| **Scorer's own, official** | **84.6% (55 of 65), missed** | **85.9% (55 of 64), met** |
| By hand, by an AI assistant | 93.8% (61 of 65), missed | 95.3% (61 of 64), met |

- **Capacity is the weak spot.** Paired by hand, all four wrong facts are capacity figures. A
  person must check every row, above all the capacity.
- **Roundups do not work yet.** In the one roundup tried, it found 1 of 9 sites. The 30
  articles were all mainly about one project.
- **Against version 1:** on the same articles, paired by hand, version 1 got 52.5% correct and
  96.9% found. Most of the gain is from leaving out background sites.

Details are in [version 2 results](version-2-results.md). The tool is unchanged since commit
`2549e16`.

## Version 1

It also listed background sites, a wider task, so do not compare its scores with version 2's.
It got 68.0% correct and 66.7% found in the [test on 32 new articles](new-articles-test.md).
Its earlier small tests, and the comparison with Claude, are in [final test](final-test.md) and
[tuning decisions](tuning-decisions.md). Its code is at commit `0a55bd9`.

## Next

Nothing, unless the owner decides to improve the tool. If the owner supplies new articles in a
private folder, they give its path in chat. Do not write the path in this repo.

## Watch out for

- **All real articles so far are used up.** The 32 and the 10 earlier ones can be used for
  tuning. The 30 final test articles must not be. Any new accuracy claim needs new articles.
- This repo is public. Article text, quotes, real answers and raw model output stay out of it.
- `answers.csv` and `holdout.txt` here are the made-up practice set, not real news.
- No model may fill in or correct an answer key. The score means nothing if one does.
- Results vary a little between runs, even with the same prompt and settings.
