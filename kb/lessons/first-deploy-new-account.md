---
type: "Lesson"
title: "First deploy on a new account"
description: "Cloudflare error 10063 means the account has no workers.dev subdomain yet."
tags: ["cloudflare", "deployment"]
timestamp: "2026-09-30"
---

# First deploy on a new account

## What happened

The login was correct, but the first deploy failed with
`You need a workers.dev subdomain in order to proceed [code: 10063]`.

## Why

A new account has no `workers.dev` subdomain until someone opens Workers & Pages in the
Cloudflare dashboard for the first time.

## Rule

Ask the owner to open Workers & Pages once, then rerun the same deploy. Do not change the
code or give the token more permissions.

Source: https://github.com/smeyerhuky/cc-harness (`kb/lessons/first-deploy-new-account.md`), adapted
