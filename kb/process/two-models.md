---
type: "Playbook"
title: "Work with two models"
description: "How a cloud model plans and reviews while a local model does the small steps."
tags: ["process", "models", "routing"]
timestamp: "2026-12-30"
---

# Work with two models

Both models read the same files. They pass work to each other through the project's
`kb/tasks.md`, never through chat history.

| Step | Model | What it does |
|---|---|---|
| Plan | Cloud | Writes small tasks in `kb/tasks.md`, each with a check |
| Do | Local | Takes one task, does it, runs the check |
| Review | Cloud | Reads the changes and fixes the page behind any failure |

## Planning: write tasks a small model can finish

- One task changes one or two files and fits in one session.
- List every file to read. Do not make the local model search for them.
- Name the one or two `kb/` pages it needs in `Pages:`. The script prints their contents,
  because small models often answer without opening a page they were told to read.
- Say exactly what the result looks like. Include an example if the format matters.
- The check is a command with a clear pass or fail. If you cannot write one, mark
  the task `cloud`.

## Doing: one task per session

1. Run `python3 scripts/next_task.py <slug> local`. Do only the task it prints.
2. Read only the files the task lists.
3. Run the check. If it passes, set `Status: done`.
4. If it fails, fix it and run the check once more. If it fails again, stop. Set
   `Model: cloud` and add a `Note:` line with the exact error.

Never change a check to make it pass.

## Reviewing: fix the cause

For each task that came back, decide why. If the instructions were unclear or a fact
was missing, fix the page and set it back to `local`. If the task needed more
reasoning than the local model has, do it yourself and record that in
[what to offload](../models/what-to-offload.md).
