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
with the scores above. Frozen at commit `2549e16`.

| Articles | Correct (target 95%) | Found (target 80%) |
|---|---|---|
| **Final test: 30 new, one run** | **84.6% (55 of 65), missed** | **85.9% (55 of 64), met** |
| 10 held back, one run | 95.0% (19 of 20), met | 48.7% (19 of 39), missed |

The final test used articles mainly about one project. Roundups are a known weakness: the
model can take one for an article about a single site and drop the rest. A person must check
every row. See [version 2 results](version-2-results.md).

## Next

Nothing, unless the owner decides to improve the tool. Task 9 in [tasks](tasks.md) has been
run once, and its check failed. If the owner supplies new articles in a private folder, they
give its path in chat. Do not write the path in this repo.

For version 2, the owner decides what comes next. The 10 held-back articles are used up. No
tuning is allowed on the 30 final test articles, so any new version needs new articles.

## Watch out for

- **The 32 articles are used up.** They can be used for tuning, but any new accuracy claim
  needs new articles. The same goes for the 10 practice and 10 earlier real articles.
- This repo is public. Article text, quotes, real answers and raw model output stay out of it.
- `answers.csv` and `holdout.txt` here are the made-up practice set, not real news.
- No model may fill in or correct an answer key. The score means nothing if one does.
- Results vary a little between runs, even with the same prompt and settings.
