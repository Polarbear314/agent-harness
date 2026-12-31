---
type: "Policy"
title: "Controlled vocabulary"
description: "Choose tags from one agreed list so the same idea is never filed under two names."
tags: ["library-science", "vocabulary"]
timestamp: "2026-12-30"
---

# Controlled vocabulary

If one page is tagged `deploy` and another `deployment`, an agent looking for one misses
the other. Nothing reports an error, so nobody notices.

The list of allowed tags is `kb/library-science/vocabulary.json`:

```
"deployment": {"use": "Getting something live", "use_for": ["deploy", "ship", "hosting"]}
```

- The key is the tag to use.
- `use` says what it covers.
- `use_for` lists other words people try. The linter rejects those as tags and names the
  right one. Search treats them as the same word.

## Choosing tags

1. Pick one to three tags from the list.
2. If none fits, check `use_for` for a word close to yours.
3. If there is still nothing, add a tag. Write its `use` line, and list the other words
   someone might try. Add a tag only if you expect at least two pages to share it.

Tags are lowercase with hyphens. `python3 scripts/lint_kb.py` checks all of this.

Source: https://github.com/smeyerhuky/cc-harness (`kb/library-science/authority-control.md`), adapted
