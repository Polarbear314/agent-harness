---
type: "Playbook"
title: "Close a session"
description: "What to do before you stop working, so the next session can pick up from here."
tags: ["process", "handoff"]
timestamp: "2026-12-30"
---

# Close a session

Do this whenever the session changed something.

1. **Handoff.** Rewrite the project's `kb/handoff.md`: where things stand and
   what to watch out for. Tasks and their status live in `kb/tasks.md`. Replace old text. Do not append.
2. **Log.** Add one to three bullets under today's date at the top of `kb/log.md`.
3. **Decisions.** If a choice was made between real options, add it to
   `kb/decisions.md` with the reason.
4. **Lessons.** If something failed and took more than one try to fix, write a lesson
   in [the page format](write-a-kb-page.md). If it applies to one project, put it in
   that project. Otherwise use `kb/lessons/`.
5. **Scripts.** If the same steps were done twice, propose a script.
6. Run `python3 scripts/lint_kb.py`, then commit.

Every few weeks, also do a [shelf-read](../library-science/shelf-read.md).

A lesson that contradicts an existing page means the page is wrong. Fix it, or
[retire it](../library-science/retire-a-page.md).
