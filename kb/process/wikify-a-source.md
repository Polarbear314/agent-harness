---
type: "Playbook"
title: "Break down a source"
description: "Turn a PDF, website, docs folder or transcript into small linked pages."
tags: ["process", "sources"]
timestamp: "2026-12-30"
---

# Break down a source

The full guide is `.claude/skills/wikify/SKILL.md`. Claude Code loads it by itself. With
any other tool, read that file and follow it. In short:

1. **Extract** with `python3 scripts/wiki.py extract <file, folder or URL>`. Read all of it.
2. **Plan** one page for each question a reader would ask. Show the owner the list.
3. **Write** the pages in [the page format](write-a-kb-page.md). Keep numbers exact.
4. **Connect** them with `python3 scripts/wiki.py index <folder>`.
5. **Check** with `python3 scripts/wiki.py verify <folder> <extracted text>`, then
   `python3 scripts/lint_kb.py`. Compare five claims with the source by eye.

## Which model

A cloud model reads the source and plans, because mistakes there spread to every page. A
local model can write single pages if its task gives it one page of the plan and only the
part of the extracted text that it needs. Its check is the `verify` command above.

## Before it goes in a public repo

Check that the source may be shared. Course readings, textbooks and paid reports usually
may not. Keep pages made from those in a private repo or vault. The extracted text stays in
`.cache/`, which git ignores.
