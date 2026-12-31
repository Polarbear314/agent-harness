---
type: "Reference"
title: "Local setup"
description: "Settings that make or break a local model used as an agent."
tags: ["models", "ollama"]
timestamp: "2026-12-30"
---

# Local setup

## Raise the context length first

Ollama picks a default from available memory. Under 24 GiB it is only 4k tokens.
An agent will silently lose its instructions at that size. Ollama recommends at
least 64,000 for agents and coding tools.

```
OLLAMA_CONTEXT_LENGTH=32000 ollama serve   # 16 GB machine; use 64000 if it fits
ollama ps      # CONTEXT shows the real length, PROCESSOR should say 100% GPU
```

If PROCESSOR shows part CPU, the model plus context does not fit. Use a smaller
model or a shorter context. On 16 GB, start at 32,000. That is below the
recommendation, but pages here are small. Close other large apps first.

Source: https://docs.ollama.com/context-length

## Choose a model by memory

Model rankings change monthly, so check before you download. As of December 2026,
one published guide suggests `qwen3.5:9b` for 16 GB and `qwen3.8:27b` for 24 to 32 GB.

Source: https://atomicagent.io/blog/best-local-llm-for-coding/

Then score it on this repo's own tasks. That result matters more than a ranking.

## Which file each tool reads

- Hermes loads one project file, the first it finds. `.hermes.md` beats `AGENTS.md`,
  so do not add a `.hermes.md` here.
- Claude Code reads `CLAUDE.md`, which imports `AGENTS.md`.

Source: https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files
