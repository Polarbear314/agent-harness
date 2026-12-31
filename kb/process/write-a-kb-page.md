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

Start with these five fields, in this order. Then one `#` heading.

```
---
type: "Lesson"
title: "Short title"
description: "One sentence that says when to open this page."
tags: ["topic"]
timestamp: "YYYY-MM-DD"
---
```

`type` is one of: `Concept`, `Policy`, `Playbook`, `Reference`, `Lesson`, `Decision`.

Choose tags from [the vocabulary](../library-science/controlled-vocabulary.md).

## Lessons have three sections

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
