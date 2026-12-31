---
type: "Lesson"
title: "Build cache committed"
description: "A tool's cache folder ends up in a commit."
tags: ["git", "deployment"]
timestamp: "2026-07-15"
---

# Build cache committed

## What happened

Running a project locally created a `.wrangler/` folder. The next `git add` committed it.

## Why

Most build tools write a cache folder next to the code the first time they run, and there
was no `.gitignore` yet.

## Rule

Create the project's `.gitignore` before running a tool for the first time.

| Tool | Ignore |
|---|---|
| Wrangler | `.wrangler/` |
| npm | `node_modules/` |
| Next.js | `.next/` |
| Vite | `dist/`, `.vite/` |
| Vercel | `.vercel/` |
| Python | `__pycache__/`, `.venv/` |

If it is already committed: `git rm -r --cached <folder>`, then add it to `.gitignore`.

Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/wrangler-cache-pollution.md`), adapted
