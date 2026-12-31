---
type: "Reference"
title: "Site Extractor final test"
description: "Scores for qwen on the 3 set-aside real articles, and for Claude on all 10."
tags: ["verification", "models"]
timestamp: "2026-12-31"
---

# Final test

Run on 2026-12-31 with the prompt, rules and script checks of commit `84549ea`. The plan was
written first, in [real news tuning decisions](tuning-decisions.md). Targets are for facts: 95% correct, 80% found.

## qwen3.5:9b on the 3 set-aside articles

| | Facts correct | Facts found | Site names correct |
|---|---|---|---|
| Run 1 | 100% (7 of 7) | 100% (7 of 7) | 66.7% (2 of 3) |
| Run 2 | 100% (7 of 7) | 100% (7 of 7) | 66.7% (2 of 3) |
| Run 3 | 100% (7 of 7) | 100% (7 of 7) | 66.7% (2 of 3) |
| **Total** | **100% (21 of 21)** | **100% (21 of 21)** | **66.7% (6 of 9)** |

Strict score, total: 57.1% (12 of 21) correct and found. All three runs gave the same rows, so
this is 7 facts checked three times, not 21 separate facts. The one mistake was a shortened
site name.

## claude-opus-5-6 on all 10, once

| | Facts correct | Facts found | Site names correct |
|---|---|---|---|
| The 7 used for tuning | 62.5% (10 of 16) | 55.6% (10 of 18) | 25.0% (2 of 8) |
| The 3 set aside | 75.0% (6 of 8) | 85.7% (6 of 7) | 75.0% (3 of 4) |

**The prompt was tuned for qwen, not for Claude,** so this does not show which model is better.
Claude mostly shortened developer names, as the prompt asks. In articles with two sites, a
name that does not match also loses the facts. Pairing those sites by hand, which is not the
official score, gives Claude 100% (16 of 16) correct and 88.9% (16 of 18) found on the 7. That
is the same as qwen's tuned result.

Its other mistakes: one county left blank, one site missed, and one extra site, which is a
Bitcoin mining project. The owner had left it out of the key, but the rules did not say so
yet. If it counted, qwen's found score would be 7 of 9 (77.8%), below the target.

## Time per article

- **qwen:** 22 seconds in run 1, which includes loading the model, then 7 in runs 2 and 3.
  Repeats of the same article may be faster than new ones.
- **Claude:** 7 seconds.
