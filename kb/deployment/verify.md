---
type: "Policy"
title: "Deployed is not working"
description: "How to prove a deploy works, and what to say when you cannot."
tags: ["deployment", "verification"]
timestamp: "2026-12-30"
---

# Deployed is not working

When a deploy command succeeds, the platform has accepted the upload. It does not mean a
visitor gets the right page. Settings, secrets, DNS or a service it depends on can still
be broken.

| Level | Check | What it misses |
|---|---|---|
| 1. Local | Run it on this machine in the platform's runtime | Anything about the deploy itself |
| 2. Live request | Request the live URL and read the response | Browser, login and region problems |
| 3. Real user | A person opens it and uses it | Very little |

Go as high as you can. At level 2, test the main feature, not only that the home page
returns 200. A page can load while its data is failing.

## Say exactly what you checked

> Deployed to <URL>. It worked locally. I could not reach the live URL from this
> environment, so please open it to confirm.

Never write "deployed successfully" alone if you only reached level 1.

## When a check fails

Read the error before trying again. A 502 or 504 may clear on a second try. A blocked or
refused request will not. An agent's sandbox can also block a site that is working fine:
see [sandbox cannot reach the live site](../lessons/sandbox-cannot-reach-site.md).

Source: https://github.com/smeyerhuky/cc-harness (`kb/concepts/verification-vs-deployment.md`), adapted
