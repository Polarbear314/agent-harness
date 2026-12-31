---
type: "Playbook"
title: "Fast pages"
description: "Make a site with big images, videos or PDFs load quickly."
tags: ["deployment", "performance"]
timestamp: "2026-12-30"
---

# Fast pages

Many visitors look at a site for a minute, so the first screen has to load fast. Large
media is the usual cause of a slow one.

1. **Measure first.** Open the browser's Network tab with the cache off. Sort by size.
2. **Images:** make a small thumbnail of each one and show those. Load the full size when
   someone opens it. Add `loading="lazy"` to images below the first screen.
3. **Videos:** show a poster image and set `preload="none"`. Use a host that supports range
   requests, so the video plays while it loads.
4. **PDFs:** link to them, or load them when opened. Do not embed them in the first screen.
5. **Caching:** give files names that change when their content does, and let browsers keep
   them for a long time.
6. **Measure again** on a phone or with slow network simulation. Record both numbers in
   the project's log.

Do the thumbnails with a script, so new images get them too.
