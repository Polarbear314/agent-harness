---
type: "Playbook"
title: "Agent environments"
description: "Set up a cloud sandbox so tools and settings are ready when a session starts."
tags: ["environment", "deployment"]
timestamp: "2026-12-30"
---

# Agent environments

A cloud session starts on a clean machine. If the agent has to install tools each time,
that costs tokens and goes wrong in new ways. Put the setup in a script.

1. **Ask what is missing.** In a new session, ask the agent to run the project's checks.
   Note each tool, package or site it could not reach.
2. **Write a setup script** that installs those. Use exact versions. It must be safe to run
   twice, and stop on the first error (`set -e`).
3. **Add settings** as environment variables. For keys, follow
   [Keep secrets safe](secrets.md).
4. **Allow only the network access the project needs.**
5. **Test it** in a fresh session: run the project's checks without installing anything.

Make one environment for each kind of work, not one for each project. Name it for what it
can do, such as `web` or `data`.

Keep a copy of the script in the repo so it is versioned, and note which environment a
project uses in its `AGENTS.md`.

If the sandbox blocks something for good, record it as a
[lesson](../lessons/index.md) so the next session does not try again.
