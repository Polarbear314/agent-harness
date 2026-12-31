---
type: "Reference"
title: "Site Extractor handoff"
description: "Where the project stands and what to watch out for."
tags: ["handoff"]
timestamp: "2026-12-31"
---

# Handoff

## Where things stand

The scorer and the extractor work. On the 7 tuning articles of the made-up practice set,
`qwen3.5:9b` scored 95.0% correct (19 of 20) and 95.0% found (19 of 20) on 2026-12-31.
That is exactly at the 95% target. The one miss is a site name: the model wrote
`Brightwell Systems Cassel` and the answer is `Brightwell Cassel`.

The 3 set-aside articles have not been opened or run. Their answers in `answers.csv` were
visible to the cloud model that did the tuning, but it did not use them.

## Next

Task 7 in [tasks](tasks.md), when the owner says so. Then the owner replaces the practice
set with 10 real articles and answers them by hand.

TODO: where the private article folder is. Tell the agent in chat. Do not write the
path in this repo.

## Watch out for

- This repo is public. Article text, quotes and raw model output stay outside it.
- The practice set is made up. Do not report its score as a result on real news.
- No model may fill in or correct `answers.csv`. The score means nothing if one does.
- Do not read the 3 set-aside articles, or tune anything on them.
