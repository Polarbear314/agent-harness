---
type: "Playbook"
title: "Shelf-read"
description: "A regular review that finds old pages, duplicates, and lessons that belong to every project."
tags: ["library-science", "process"]
timestamp: "2026-12-30"
---

# Shelf-read

Do this every few weeks, or after finishing a big piece of work. Use a cloud model. It
takes judgment.

1. Run `python3 scripts/library.py shelf-read`. It lists pages to look at:

   | Label | Question to answer |
   |---|---|
   | `OLD`, `DUE` | Is it still true? Check its source, then update the date or retire it |
   | `PROMOTE?` | Would this project's lesson help other projects? |
   | `ALIKE` | Do two pages say the same thing? |

2. **Move shared knowledge up.** If two projects wrote down the same thing, put it in the
   root `kb/` once. Retire both project pages and point to the new one. Otherwise the
   copies drift apart and agents get different answers.
3. **Look for drift.** Compare each project's `AGENTS.md` with what its code does now. Fix
   whichever one is wrong.
4. **Split long pages.** The linter warns about these.
5. Run `python3 scripts/library.py test` and `python3 scripts/lint_kb.py`.

Show the owner the list of changes before making them. Retiring and merging pages changes
what every later session will believe.
