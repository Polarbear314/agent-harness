---
type: "Playbook"
title: "Cloudflare Workers"
description: "The smallest files, commands and logins to deploy a Worker."
tags: ["deployment", "cloudflare"]
timestamp: "2026-12-30"
---

# Cloudflare Workers

Follow the [deploy lifecycle](lifecycle.md). These are the Cloudflare details.

## Files, in `projects/<name>/`

`src/index.js`:

```
export default {
  fetch() {
    return new Response("hello\n");
  },
};
```

`wrangler.jsonc`, with today's date for a new project:

```
{
  "name": "<name>",
  "main": "src/index.js",
  "compatibility_date": "YYYY-MM-DD"
}
```

`.gitignore`, created before you run Wrangler: `.wrangler/` and `node_modules/`.

## Commands

```
npx wrangler dev --port 8787         # check locally, no login needed
curl -s http://127.0.0.1:8787/       # from a second terminal
npx wrangler deploy                  # deploy to your account
npx wrangler rollback                # undo: return to an earlier version
```

## Logging in

| Way | Use it when |
|---|---|
| `npx wrangler login` | You are at a computer with a browser |
| `CLOUDFLARE_API_TOKEN` variable | A sandbox or GitHub Actions. Give it only the Workers permissions it needs |
| `npx wrangler deploy --temporary` | A quick demo with no account. [Gone after 60 minutes](../lessons/temporary-deploy-expires.md) unless claimed |

## Known problems

- [First deploy on a new account fails](../lessons/first-deploy-new-account.md)
- [A preview fails but production works](../lessons/preview-inherits-no-bindings.md)

Source: https://github.com/smeyerhuky/cc-harness (`kb/platforms/`), adapted
Source: https://developers.cloudflare.com/workers/platform/claim-deployments/
