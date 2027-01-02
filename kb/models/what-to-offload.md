---
type: "Policy"
title: "What to offload"
description: "Which work goes to a local model, and how to decide with evidence."
tags: ["models", "routing"]
timestamp: "2027-01-01"
---

# What to offload

Files can give a small model knowledge, procedures and format. They cannot give it
the reasoning needed for long or open-ended work. So offload by task type, and
prove each one.

## Starting guess

This table is an assumption until an eval backs it up.

| Work | Start with |
|---|---|
| Simple extraction, such as fields from a short text, tagging, reformatting | Local |
| Pulling facts from news articles | Local for a first pass, then a person checks the facts |
| Filling in a template from notes | Local |
| Small functions that have tests | Local |
| Summaries that a person will check | Local |
| Planning a project, writing the spec | Cloud |
| Breaking down a new source into pages | Cloud |
| Changes across many files, unclear bugs | Cloud |
| Anything with no check | Cloud, then a person reads it |

## Move a task to local when

1. It has a check that code can run.
2. There is an eval for it in `evals/tasks/`.
3. The local model passes at least 9 of 10 runs, and does about as well as the cloud
   model on the same task.

If it fails, fix the page or the script first and run it again. If it still fails,
keep that task on the cloud model.

## Pattern that works for bigger jobs

The cloud model writes the plan and the checks. The local model does each small step.
The checks decide what gets accepted. Two failures on one step sends it back to the
cloud model.

## Measured results

`qwen3.5:9b`, 2026-12-30, 10 runs each. Add rows after each new run.

| Task | Setup | Passed | After one retry |
|---|---|---|---|
| Extract facts to JSON | Rules only | 10/10 | not tried |
| Write a page in our format | Page handed over | 10/10 | 10/10 |
| Answer from a procedure | Page handed over | 10/10 | not tried |
| Small Python function | Rules only | 9/10 | 10/10 |
| Unit math | Rules only | 10/10 | not tried |

These are small tasks. An earlier run that day, before some fixes, had 8/10 on extraction and
6/10 on Python, so keep a check on both. Not yet compared with a cloud model.

## Real use: pulling facts from news

`qwen3.5:9b` in site-extractor. Targets: 95% correct, 80% found. Version 2 reports only the
sites an article is about, and ran once on 30 new articles, mainly about one project each:

| Pairing of sites | Facts correct | Facts found |
|---|---|---|
| Scorer's own, official | 84.6% (55 of 65), missed | 85.9% (55 of 64), met |
| By hand, by an AI assistant | 93.8% (61 of 65), missed | 95.3% (61 of 64), met |

Paired by hand, status was right 30 of 30 times and capacity only 15 of 19. Roundups of many
sites do not work yet. See [version 2 results](../../projects/site-extractor/kb/version-2-results.md).

Version 1 had a wider task, so its scores are not comparable. It looked perfect on 7 facts, then
got 68.0% correct and 66.7% found on
[32 new articles](../../projects/site-extractor/kb/new-articles-test.md).

A local model can do a first pass at this work, but a person must check the facts before they
are used, above all the numbers. Passing 10/10 on small extraction tasks did not carry over to
real news. How it was done:
[ask small models small questions](../lessons/ask-small-models-small-questions.md).
