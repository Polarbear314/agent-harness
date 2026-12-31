---
type: "Concept"
title: "Why library science"
description: "What libraries already solved, and where each idea lives in this repo."
tags: ["library-science"]
timestamp: "2026-12-30"
---

# Why library science

A new session is like a visitor to a library. It did not write the pages, cannot read
them all, and needs the right two or three quickly. Libraries have worked on that
problem for a very long time.

| Library practice | Problem it solves | Here |
|---|---|---|
| Authority control | One idea filed under many names | [Controlled vocabulary](controlled-vocabulary.md) |
| Cataloging | Judging a book without opening it | The five fields at the top of each page |
| Classification | Knowing which shelf to go to | Folders, and an `index.md` in each |
| Information retrieval | Returning the right few items | `library.py find`, [retrieval tests](test-the-library.md) |
| Reference interview | Working out what someone really needs | Asking one question before starting |
| Citation | Tracing a claim to its origin | The `Source:` line on a page |
| Weeding | Shelves full of things no longer true | [Retire a page](retire-a-page.md) |
| Shelf-reading | Items slowly drifting out of place | [Shelf-read](shelf-read.md) |

## Does a page earn its place?

Add a page only if a future session with a specific need would look for it. A note that
matters to today's work alone belongs in the commit message or the project's log.

This matters most for small models. They have less room for irrelevant pages, and are
less likely to notice when two pages disagree.

Source: https://github.com/smeyerhuky/cc-harness (`kb/library-science/`), adapted
