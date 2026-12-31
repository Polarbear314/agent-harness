---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2026-12-31"
---

# Handoff

## Where things stand

The extractor and scorer run, but **the extractor missed both targets on 32 new articles**.
Facts from `qwen3.5:9b` on real news:

| Articles | Correct (target 95%) | Found (target 80%) |
|---|---|---|
| **32 new, one run** | **68.0% (102 of 150)** | **66.7% (102 of 153)** |
| Earlier: 7, untuned | 80.0% (16 of 20) | 88.9% (16 of 18) |
| Earlier: same 7, after tuning on them | 100% (16 of 16) | 88.9% (16 of 18) |
| Earlier: 3 set aside, same in three runs | 100% (7 of 7) | 100% (7 of 7) |

The 3 set-aside articles held only 7 facts, too few to show general accuracy. The main site
of each article scored 84.7% correct and found (61 of 72). That is a breakdown, not the main
score. Most wrong facts, 29 of 48, were on sites not in the answers.

The answers for the 32 are AI-checked only, not human-verified. Details are in
[test on 32 new articles](new-articles-test.md). The earlier tests, and the comparison with
Claude, are in [final test](final-test.md). A person should check every row, names included.

## Version 2, on branch `site-extractor-v2`

It reports only the site or sites an article is about, a narrower task, so do not compare it
with the scores above. Frozen at commit `2549e16`. On 10 held-back articles it got 95.0% of
facts correct (19 of 20) but **found only 48.7% (19 of 39), far below the 80% target**. The
tuning score of 95.5% found did not carry over. See
[version 2 results](version-2-results.md).

## Next

Nothing, unless the owner decides to improve the tool. Task 9 in [tasks](tasks.md) has been
run once, and its check failed. If the owner supplies new articles in a private folder, they
give its path in chat. Do not write the path in this repo.

For version 2, the owner decides what comes next. It should not replace version 1 on this
result alone, and any further tuning needs new held-back articles.

## Watch out for

- **The 32 articles are used up.** They can be used for tuning, but any new accuracy claim
  needs new articles. The same goes for the 10 practice and 10 earlier real articles.
- This repo is public. Article text, quotes, real answers and raw model output stay out of it.
- `answers.csv` and `holdout.txt` here are the made-up practice set, not real news.
- No model may fill in or correct an answer key. The score means nothing if one does.
- Results vary a little between runs, even with the same prompt and settings.
