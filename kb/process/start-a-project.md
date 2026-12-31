---
type: "Playbook"
title: "Start a project"
description: "Create a project from the template and fill in its first files."
tags: ["process", "projects"]
timestamp: "2026-12-30"
---

# Start a project

1. Choose a slug: lowercase letters, digits and hyphens. Example: `grid-watch`.
2. Run the script. It copies the template, fills in names and dates, and adds the
   project to `projects/index.md`.

   ```
   python3 scripts/new_project.py grid-watch "Grid Watch"
   ```

3. Fill in `kb/spec.md` first: who it is for, what done looks like, what is out of
   scope. Ask the owner for anything missing. Leave `TODO` where there is no answer.
4. Fill in the project's `AGENTS.md`: one paragraph on what it is, and the commands
   to build, run and test it.
5. Mark the spec task done in `kb/tasks.md`, then add the first real tasks as
   [this page](two-models.md) describes.
6. Run `python3 scripts/lint_kb.py`. Fix every error.

Pages follow [the page format](write-a-kb-page.md).
