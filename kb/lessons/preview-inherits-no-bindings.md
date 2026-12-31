---
type: "Lesson"
title: "Preview inherits no bindings"
description: "A Cloudflare preview returns 500 while local and production work."
tags: ["cloudflare", "deployment", "verification"]
timestamp: "2026-09-30"
---

# Preview inherits no bindings

## What happened

A Worker preview showed its page, but its API returned 500. The same code worked locally.

## Why

Previews do not copy variables or bindings (databases, storage) from the top level of
`wrangler.jsonc`. The code was reading settings that did not exist. Local runs use the top
level, so they cannot catch this.

## Rule

Declare every variable and binding again in the `previews` block. Test an API route on the
preview, not only the page.

Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/worker-previews-in-ci.md`), adapted
