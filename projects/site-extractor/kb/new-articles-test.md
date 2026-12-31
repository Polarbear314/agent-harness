---
type: "Reference"
title: "Site Extractor test on 32 new articles"
description: "Both targets missed on 32 new real articles: 68.0% of facts correct, 66.7% found."
tags: ["verification", "models"]
timestamp: "2026-12-31"
---

# Test on 32 new articles

`qwen3.5:9b` ran once on 2026-12-31 with the version frozen at commit `238d7ee`. All 32
articles finished, in 19 minutes 15 seconds. The plan and its correction were written before
scoring, in [the plan](new-articles-plan.md).

## Result: both targets were missed

| Facts | Target | Result | Met? |
|---|---|---|---|
| Correct | 95% | 68.0% (102 of 150) | No |
| Found | 80% | 66.7% (102 of 153) | No |

The one-sided 95% lower bound for correct is 61.2%. Facts from the same article are not
independent, so the true uncertainty is larger.

**The answers are AI-checked, not human-verified.** The score measures agreement with that
key. Mistakes shared by the AI and the tool would not show up.

## Detail

| Facts | Correct | Lower bound | Found |
|---|---|---|---|
| Main site of each article | 84.7% (61 of 72) | 76.0% | 84.7% (61 of 72) |
| Other sites | 52.6% (41 of 78) | 42.7% | 50.6% (41 of 81) |
| Data Center Dynamics | 59.7% (43 of 72) | 49.4% | 86.0% (43 of 50) |
| All other sources | 75.6% (59 of 78) | 66.3% | 57.3% (59 of 103) |
| Capacity | 60.6% (20 of 33) | 44.8% | 71.4% (20 of 28) |
| Status | 62.7% (52 of 83) | 53.1% | 68.4% (52 of 76) |
| County | 88.2% (30 of 34) | 75.1% | 61.2% (30 of 49) |
| Matched sites only | 84.3% (102 of 121) | 77.8% | 80.3% (102 of 127) |

"Matched sites only" leaves out extra and missed sites, so it is not the main score.

- **Sites:** 63 paired, 20 extra in the output, 17 missed.
- **The 48 wrong facts:** 29 on extra sites, 9 with a wrong value, 10 that should be blank.

## What went wrong

The same 48 wrong facts, sorted by cause:

| Wrong facts | Cause |
|---|---|
| 29 | On sites not in the answers, mostly background sites |
| 11 | Wrong or unsupported status, such as reading "approved" as operating |
| 4 | Power supply or generation used as the data center's size |
| 4 | Other |

## The project's own scorer

This one pairs sites by name, not with the locked pairs.

| | Correct | Found |
|---|---|---|
| Strict score | 51.3% (77 of 150) | 50.3% (77 of 153) |
| Facts | 56.7% (85 of 150) | 55.6% (85 of 153) |
| Site names | 55.4% (46 of 83) | 57.5% (46 of 80) |

## With the old answers

Before the correction, the key had 85 sites and 158 facts. Against it, facts are 71.3%
correct (107 of 150, lower bound 64.6%) and 67.7% found (107 of 158). Both targets are missed
with either key. The correction lowered both scores.
