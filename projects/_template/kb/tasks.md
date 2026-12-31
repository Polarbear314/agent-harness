---
type: "Reference"
title: "{{TITLE}} tasks"
description: "Small tasks, each marked for a cloud or local model, with a check."
tags: ["tasks"]
timestamp: "{{DATE}}"
---

# Tasks

Do them in order. Status is `open` or `done`. `Pages` is optional: paths from the
repo root, printed with the task. Copy this shape for each new task:

```
## 2. Short name
Model: local
Status: open
Files: src/parse.py, tests/test_parse.py
Pages: kb/deployment/verify.md
Do: What to change, and what the result looks like.
Check: python3 -m unittest tests.test_parse
```

## 1. Write the spec
Model: cloud
Status: open
Files: kb/spec.md
Do: Interview the owner and fill in every section. Then add the next tasks here.
Check: no TODO is left in kb/spec.md, and the owner agrees with it
