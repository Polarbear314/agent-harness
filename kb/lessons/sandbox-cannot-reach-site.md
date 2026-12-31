---
type: "Lesson"
title: "Sandbox cannot reach the live site"
description: "An agent gets a 403 or error 1042 from a site that works."
tags: ["environment", "deployment", "verification"]
timestamp: "2026-07-15"
---

# Sandbox cannot reach the live site

## What happened

After a good deploy, an agent in a cloud sandbox requested the `workers.dev` URL and got a
403 with `error code: 1042`. The site was fine in a normal browser.

## Why

The sandbox's network was blocking the request. In this case, Cloudflare does not let one
Worker call another this way, and the sandbox's own proxy was a Worker. Trying again never
helps.

## Rule

Do not report the site as broken, and do not report it as working. Say what you checked,
give the owner the URL, and ask them to open it.

Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/sandbox-egress-limits.md`), adapted
