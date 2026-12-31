---
type: "Playbook"
title: "Test the library"
description: "Measure whether a change to a page helps or hurts the agents that use it."
tags: ["library-science", "retrieval", "verification"]
timestamp: "2026-12-30"
---

# Test the library

A page can read well and still make agents worse. There are two tests.

## 1. Can the page be found? (free, takes a second)

```
python3 scripts/library.py test
```

This asks the questions in `retrieval-tests.json` and checks that the right page is in
the top three. For each miss, fix the page's title, description or tags so they use the
words a person would use. Do not reword the question to make it pass.

Add a question whenever an agent failed to find a page that existed. Write it the way it
was really asked.

## 2. Does the page help? (uses a model)

Give the model the same task before and after the change.

```
python3 evals/run.py --model local --runs 10 --save-baseline   # before
python3 evals/run.py --model local --runs 10                   # after
```

The second run says whether each task got better or worse.

| Result | Do this |
|---|---|
| More runs pass | Keep the change and save a new baseline |
| Same passes, fewer tokens | Keep the change and save a new baseline |
| Same passes, more tokens | Usually undo it |
| Fewer runs pass | Undo it |

One or two runs prove nothing, because a model's answers vary. Use at least ten.

Source: https://github.com/smeyerhuky/cc-harness (`kb/library-science/`), adapted
