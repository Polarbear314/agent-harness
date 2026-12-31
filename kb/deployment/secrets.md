---
type: "Policy"
title: "Keep secrets safe"
description: "Where API keys go, and what an agent can still see."
tags: ["deployment", "secrets"]
timestamp: "2026-12-30"
---

# Keep secrets safe

1. **Never in the repo.** Not in code, config, a kb page or a test. Commit a
   `.env.example` with the names and no values.
2. **On your machine:** in a `.env` file, which this repo ignores.
3. **On a platform:** in its secrets or environment settings.
4. **Never in the browser.** Anything sent to the page is public. Calls that need a key
   go through your own server code.

## An environment variable is not hidden from the agent

It keeps a key out of files and prompts. But an agent that can run commands can also
print its environment. So give agents keys that would do little harm if leaked:

- a separate key for each environment, never your main one
- only the permissions it needs
- a low spending limit
- easy to cancel

Do not run commands that print secrets, such as `env` or `cat .env`. To check that a key
is set without showing it: `test -n "$MY_KEY" && echo set`.

For tests, use a fake server that returns saved responses. It is free and needs no key.

## If a key leaks

Cancel it and make a new one first. Clean up the repo second. Deleting the file is not
enough, because git history and copies still have it.
