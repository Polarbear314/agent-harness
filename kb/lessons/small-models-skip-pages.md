---
type: "Lesson"
title: "Small models skip pages"
description: "A local model answers without opening the page it was told to read, or keeps reading and never answers."
tags: ["models", "routing", "tasks"]
timestamp: "2026-12-30"
---

# Small models skip pages

## What happened

`qwen3.5:9b` had to find the right page in this repo by itself. It passed 11 of 20 runs.
Often it guessed without opening any page, and once cited a page it had not opened. Other
times it kept opening files and never answered. A rule in `AGENTS.md` telling it to open the
page first did not fix this.

With the page's text placed in the prompt, the same model passed 20 of 20. On the page
writing task it also read 88% fewer tokens.

## Why

Unknown for certain. The model could use the page once it had it. Deciding what to open, and
when to stop, was the unreliable part.

## Rule

Do not ask a small model to find its own pages. Name them in the task's `Pages:` line, and
let `scripts/next_task.py` print them. See [two models](../process/two-models.md).

Source: eval run of 2026-12-30, tasks `kb-page` and `new-project`, 10 runs per mode
