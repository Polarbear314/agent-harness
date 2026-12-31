---
type: "Policy"
title: "What to offload"
description: "Which work goes to a local model, and how to decide with evidence."
tags: ["models", "routing"]
timestamp: "2026-12-30"
---

# What to offload

Files can give a small model knowledge, procedures and format. They cannot give it
the reasoning needed for long or open-ended work. So offload by task type, and
prove each one.

## Starting guess

This table is an assumption until an eval backs it up.

| Work | Start with |
|---|---|
| Extracting fields, tagging, reformatting | Local |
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

None yet. Add one row per task after each run: date, task, model, passes, tokens.
