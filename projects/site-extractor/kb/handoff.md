---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2026-12-31"
---

# Handoff

## Where things stand

The scorer and extractor work, but the final practice run missed the 95% target.
`qwen3.5:9b`, 2026-12-31, one run, about 9 seconds per article:

| Articles | Correct (target 95%) | Found (target 80%) |
|---|---|---|
| All 10 | 88.5% (23 of 26) | 85.2% (23 of 27) |
| 3 set aside | 50.0% (3 of 6) | 42.9% (3 of 7) |
| 7 used for tuning | 100% (20 of 20) | 100% (20 of 20) |

Two mistakes, both in set-aside articles:

- **08:** the site was named `Lindqvist Maple Junction`, not `Lindqvist Data Center`. Its
  three values were right, but count as wrong and missed because the name did not match.
- **10:** the county `Tolland` was right, but the script blanked it. The model ended its
  quote with "...", so the quote was not found in the article.

This is the official practice result. Afterwards the owner asked for changes to the quote
check, site names and scorer, listed in [decisions](decisions.md). They were tested only on
new made-up examples, so there is no new score.

The official untuned result on 7 real articles, `qwen3.5:9b`, 2026-12-31: facts 80.0% correct
(16 of 20) and 88.9% found (16 of 18). The 95% target was missed.

## Next

Tune on the same 7 real articles, two rounds at most, with general rules only. The other 3 are
set aside: do not open them. The real answers are private too, so they stay outside this
repo. Do not test on 08 to 10 again, because their results are known.

TODO: where the private article folder is. Tell the agent in chat. Do not write the
path in this repo.

## Watch out for

- This repo is public. Article text, quotes and raw model output stay outside it.
- The practice set is made up. Do not report its score as a result on real news.
- No model may fill in or correct `answers.csv`. The score means nothing if one does.
- Do not read the 3 set-aside articles, or tune anything on them.
