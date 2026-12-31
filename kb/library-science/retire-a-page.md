---
type: "Playbook"
title: "Retire a page"
description: "What to do with a page that is wrong, replaced or no longer needed."
tags: ["library-science", "retirement"]
timestamp: "2026-12-30"
---

# Retire a page

Do not delete an outdated page. Mark it, and point to what replaced it. Links keep
working, the history stays, and it can be undone.

Retire a page when something changed, not because it is old:

- a newer page replaces it
- the tool or platform is no longer used
- an update fixed the problem it warns about
- it turned out to be wrong

## If another page replaces it

Add two lines to the fields at the top. The path starts at the `kb/` folder.

```
status: "deprecated"
superseded_by: "/deployment/lifecycle.md"
```

## If nothing replaces it

```
status: "deprecated"
x-retired-reason: "We stopped using Vercel in March 2027."
```

Leave the rest of the page alone. Add "(retired)" to its line in `index.md`, then run
`python3 scripts/lint_kb.py`. `library.py find` skips retired pages.

To bring a page back, remove those lines.

**One exception:** if a page contains a secret or private information, delete it. Then
change the secret, because git history still has it.

Source: https://github.com/smeyerhuky/cc-harness (`kb/library-science/weeding-policy.md`), adapted to OKF v0.3
