---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2026-12-31"
---

# Handoff

## Where things stand

The project is closed. The extractor and scorer work. Facts from `qwen3.5:9b` on real news:

| Articles | Correct (target 95%) | Found (target 80%) |
|---|---|---|
| 7, untuned | 80.0% (16 of 20) | 88.9% (16 of 18) |
| Same 7, after tuning on them | 100% (16 of 16) | 88.9% (16 of 18) |
| 3 set aside, same in three runs | 100% (7 of 7) | 100% (7 of 7) |

Details, and the comparison with Claude, are in [final test](final-test.md). Site names are
still unreliable, so a person should check them.

The crypto mining rule was added after these tests. It has only been tried on made-up and
practice articles.

## Next

Nothing, unless the owner reopens it. Then do task 9 in [tasks](tasks.md). If the articles are
in a private folder, the owner gives its path in chat. Do not write the path in this repo.

## Watch out for

- This repo is public. Article text, quotes, real answers and raw model output stay out of it.
- All 10 practice and all 10 real articles have been used. None can give a fair test again.
- `answers.csv` and `holdout.txt` here are the made-up practice set, not real news.
- No model may fill in or correct an answer key. The score means nothing if one does.
- Results vary a little between runs, even with the same prompt and settings.
