---
type: "Lesson"
title: "Skipped job skips the deploy"
description: "All checks pass on GitHub Actions but the production deploy never runs."
tags: ["github-actions", "deployment"]
timestamp: "2026-09-30"
---

# Skipped job skips the deploy

## What happened

A pull request merged with every check green. The deploy job then showed as skipped.

## Why

One earlier check runs only on pull requests, so it was skipped after the merge. In GitHub
Actions, a skipped job also skips everything that depends on it, even through a summary
job that uses `always()`.

## Rule

Make the deploy depend on the summary job's result, not on nothing being skipped:

```
if: >-
  !cancelled() && needs.all-checks.result == 'success' &&
  github.event_name == 'push' && github.ref == 'refs/heads/main'
```

After setting up a deploy job, watch its first real run. A green pull request never ran it.

Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/skipped-job-skips-deploy.md`), adapted
