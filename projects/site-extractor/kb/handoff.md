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

## Version 2, in progress

On branch `site-extractor-v2`. It reports only the site or sites an article is about, and the
scorer now pairs close site names. The plan is in [decisions](decisions.md). It is task 10 in
[tasks](tasks.md). Scores for each tuning round are in
[decisions](decisions.md). The scores above
are for version 1 and a wider definition, so do not compare them with version 2.

## Next

Nothing, unless the owner decides to improve the tool. Task 9 in [tasks](tasks.md) has been
run once, and its check failed. If the owner supplies new articles in a private folder, they
give its path in chat. Do not write the path in this repo.

## Watch out for

- **The 32 articles are used up.** They can be used for tuning, but any new accuracy claim
  needs new articles. The same goes for the 10 practice and 10 earlier real articles.
- This repo is public. Article text, quotes, real answers and raw model output stay out of it.
- `answers.csv` and `holdout.txt` here are the made-up practice set, not real news.
- No model may fill in or correct an answer key. The score means nothing if one does.
- Results vary a little between runs, even with the same prompt and settings.
