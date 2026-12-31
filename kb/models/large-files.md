---
type: "Playbook"
title: "Read a large file"
description: "Search a long document for the passages you need when it will not fit in context."
tags: ["models", "context", "freelab"]
timestamp: "2026-12-30"
---

# Read a large file

If a file is longer than about 20,000 characters (5,000 tokens), do not open it.
Search it:

```
python3 scripts/search_doc.py path/to/file.pdf "What is the site's water permit limit?"
```

It prints the five passages that best match. Ask a full, specific question, because
passages are ranked by how close they are to it.

- **Not in the results?** Reword the question, then try `--keep 12`. If it is still
  missing, say you did not find it. Do not say it is not in the file.
- **Several questions?** Search once for each.

## Do not use it for

- Summaries, counts, or "list every". It shows only part of the file. Break the file
  into sections and process each one, or use a cloud model.
- Code. Passages are cut by word count, which splits functions and loses line breaks.
- Pages in `kb/`. They are already short.

## Setup

Clone https://github.com/Polarbear314/freelab next to this repo, then run
`ollama pull nomic-embed-text`.
