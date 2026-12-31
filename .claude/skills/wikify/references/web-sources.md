# Source Type: Website / URL(s)

## Fetching

```
python3 scripts/wiki.py extract https://example.com/docs/page
```

This takes one page at a time and drops menus and footers. For a docs site, find its table of
contents, sidebar or sitemap first, list the pages you will cover, and pass several URLs at
once. Do not judge a whole site from one page. Many sites also offer a `.md` version of each
page, which is cleaner.

If the text comes out nearly empty, the page is built with JavaScript. Use a browser tool, or
ask the user to save the page. If a site refuses the request, do not work around it.

## What to preserve

- **Code examples and command-line snippets verbatim.** Docs sites are often consulted for exact syntax — don't paraphrase a config flag or CLI invocation into prose.
- **Version/date context.** Web docs change; put the fetch date in each page's `timestamp`, and the URL on its `Source:` line, so a future session can check whether the live page has since diverged.
- **The site's own information architecture as a starting point.** If the site organizes itself into "Getting Started / Concepts / API Reference / Troubleshooting", that's usually a fine starting point for the wiki's own directory names — you're not obligated to invent a better structure than the source already has, though you can improve on it if the site's own organization is poor (e.g. everything crammed onto one long page).

## Handling marketing/fluff content

Web sources often mix substantive technical content with marketing copy, testimonials, or navigation cruft that WebFetch may include. Don't wikify the fluff — extract the technical substance (what the tool does, how to configure it, what the tradeoffs are) and skip boilerplate ("trusted by thousands of companies", cookie notices, etc.).

## Cross-linking to existing bundles

If this web material relates to an existing OKF bundle in the workspace (e.g. wikifying a serving framework's docs when a paper bundle about a related mechanism already exists, add the cross-links in both directions: from the new bundle into the relevant old files, and from the old files into the new bundle. This is what makes a growing collection of OKF bundles actually useful as a knowledge base rather than a pile of disconnected folders.
