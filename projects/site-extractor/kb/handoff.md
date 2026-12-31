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
`answers.csv` has only its header row.

## Next

Task 3 in [tasks](tasks.md), for the local model: write the scorer. Two things need the owner:

- Fill in `answers.csv` by hand. This can start now.
- List the 3 set-aside articles in `holdout.txt`, before task 6.

TODO: where the private article folder is. Tell the agent in chat. Do not write the
path in this repo.

## Watch out for

- This repo is public. Article text, quotes and raw model output stay outside it.
- No model may fill in or correct `answers.csv`. The score means nothing if one does.
- Do not read the 3 set-aside articles, or tune anything on them.
