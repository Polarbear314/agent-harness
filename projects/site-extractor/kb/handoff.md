---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2026-12-31"
---

# Handoff

## Where things stand

The spec and [extraction rules](extraction-rules.md) are settled with the owner. The
scorer's tests are written in `tests/test_score.py`, and fail until `src/score.py` exists.
`answers.csv` and
`holdout.txt` hold a made-up practice set, explained in [decisions](decisions.md).

## Next

Task 3 in [tasks](tasks.md), for the local model: write the scorer. After the practice run
passes, the owner replaces the practice set with 10 real articles and answers them by hand.

TODO: where the private article folder is. Tell the agent in chat. Do not write the
path in this repo.

## Watch out for

- This repo is public. Article text, quotes and raw model output stay outside it.
- The practice set is made up. Do not report its score as a result on real news.
- No model may fill in or correct `answers.csv`. The score means nothing if one does.
- Do not read the 3 set-aside articles, or tune anything on them.
