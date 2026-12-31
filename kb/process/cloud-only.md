---
type: "Playbook"
title: "Work with a cloud model only"
description: "How a cloud model takes a piece of work from spec to reviewed result by itself."
tags: ["process", "cloud"]
timestamp: "2026-12-30"
---

# Work with a cloud model only

Use this for work that is urgent, spans many files, or has no simple check. If the
work is mostly small, checkable steps, use [two models](two-models.md) instead.

1. **Spec.** Read the project's `kb/spec.md`. If the request is not covered, ask the
   owner up to three questions and update the spec before writing code.
2. **Plan.** Write tasks in `kb/tasks.md`, all marked `Model: cloud`. Tasks can be
   larger here: one complete, testable change each. Show the owner the plan if it
   changes what the project does or is hard to undo.
3. **Build.** Do the tasks in order. Run each check before setting `Status: done`.
   Give tasks to parallel subagents only when neither needs the other's result and
   their `Files:` do not overlap. The main session alone edits `kb/`.
4. **Review.** Ask the `reviewer` subagent to check the finished work against the
   spec. It has not seen the work being done, so it does not share its assumptions.
   Fix what it confirms and run the checks again.
5. **Close.** Follow [close a session](close-a-session.md).

If something turns out differently than planned, stop and update the plan first. If
it changes the scope, ask the owner. Record the answer in `kb/decisions.md`.

## Leave work for the local model

At the end, look at the tasks you just did. If a kind of task will come up again and
has a check, add it to `evals/tasks/` so a local model can be tested on it.
