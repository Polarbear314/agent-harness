---
type: "Lesson"
title: "Temporary deploy expires"
description: "A Cloudflare deploy made without an account is deleted after 60 minutes."
tags: ["cloudflare", "deployment"]
timestamp: "2026-12-30"
---

# Temporary deploy expires

## What happened

`npx wrangler deploy --temporary` gave a working URL with no login. An unclaimed one is
gone an hour later.

## Why

The flag creates a throwaway account. Cloudflare deletes it and its deploys after 60
minutes unless someone opens the claim URL that was printed.

## Rule

Use `--temporary` only for a quick demo. Give the owner the claim URL and the deadline
right away. Treat that URL as private, because whoever opens it can take over the deploy.

Source: https://developers.cloudflare.com/workers/platform/claim-deployments/
Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/temp-deploy-claim-window.md`), adapted
