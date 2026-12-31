---
type: "Policy"
title: "Write a KB page"
description: "The exact format every knowledge base page must follow."
tags: ["process", "format"]
timestamp: "2026-12-30"
---

# Write a KB page

One idea per page. A reader should be able to guess the content from the file name.
Keep a page under about 1,000 tokens (4,000 characters). If it grows past that,
split it.

## Format

Five fields in this order, then one `#` title, then `##` for every section. Here is a
complete lesson:

```
---
type: "Lesson"
title: "Map tiles blocked by missing key"
description: "The map shows gray squares because the tile key is not set."
tags: ["deployment", "secrets"]
timestamp: "2026-11-04"
---

# Map tiles blocked by missing key

## What happened

The live map showed gray squares. The console said `401 Unauthorized`.

## Why

The tile key was set on the laptop but not on the host.

## Rule

Set every name in `.env.example` on the host before deploying.
```

`type` is one of: `Concept`, `Policy`, `Playbook`, `Reference`, `Lesson`, `Decision`.

Use one to three short tags. You do not need to look them up: the linter names the right
one if yours is not [on the list](../library-science/controlled-vocabulary.md).

## Lessons have three sections

Use these exact headings, with two `#` marks:

- `## What happened`: the concrete failure, with the exact error or command
- `## Why`: the cause, or "Unknown" if it was never found
- `## Rule`: one instruction that prevents it

## Always

- Add the page to the `index.md` in its folder, using its description. A page that
  no index links to will never be found.
- Link with relative markdown links, not `[[wikilinks]]`, so links work on GitHub.
- Only the top `index.md` of a `kb/` has frontmatter. Other `index.md` files have none.
- Write instructions, not background. Give one worked example where a format matters.
- Run `python3 scripts/lint_kb.py` after any change.
