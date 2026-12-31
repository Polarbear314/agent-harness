---
type: "Playbook"
title: "Deploy lifecycle"
description: "The six steps to put any site or app online safely."
tags: ["deployment", "process"]
timestamp: "2026-12-30"
---

# Deploy lifecycle

These steps are the same on every platform. When something breaks, name the step that
failed and fix it there.

1. **Prepare.** Source files, the platform's config file, and a `.gitignore` that covers
   its cache folders. Create the `.gitignore` before running any tool.
2. **Check locally.** Run it in the closest thing to the real runtime. If you skip this,
   you cannot tell a code bug from a deploy problem.
3. **Commit.** Read `git status` first. Look for cache folders, `.env` files and
   anything private.
4. **Deploy.** Write down the URL and the version it prints.
5. **Check it live.** Open the URL and test the main thing it does. See
   [Deployed is not working](verify.md).
6. **Record.** Put the URL, version and undo command in the project's `kb/handoff.md`.

## Rules

- Ask the owner before the first deploy to a public address, and before anything that
  costs money, changes a domain, or deletes data.
- Know how to undo a deploy before you make it.
- A temporary or preview deploy can come before the commit. A production deploy cannot.
- If a deploy fails twice for the same reason, stop. Read the error and check
  [lessons](../lessons/index.md) instead of trying again.

Source: https://github.com/smeyerhuky/cc-harness (`kb/concepts/deploy-lifecycle.md`), adapted
