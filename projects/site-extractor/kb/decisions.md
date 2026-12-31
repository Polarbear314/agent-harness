---
type: "Decision"
title: "Site Extractor decisions"
description: "Choices made and why."
tags: ["decisions"]
timestamp: "2026-12-31"
---

# Decisions

Newest first. Give each one a date, the choice, the option not taken, and the reason.

## 2026-12-31: Bitcoin mining is out, chosen by the owner

- **Skip Bitcoin and other crypto mining sites.** The owner left one out of the answer key
  before the final test, but the rules did not say so until now. Claude listed that site
  in the final test and qwen did not. If it counted, qwen's found score on the 3 set-aside
  articles would be 7 of 9 (77.8%), below the 80% target. The official 7 of 7 stands.
- **The script checks this too.** On a made-up article about a mine, the rule alone did not
  work. The script now skips a site if its own quotes describe crypto mining.
- **Not tested on real news.** This changed the prompt and code after the final test.

## 2026-12-31: Plan for the final test, written before running it

- **Frozen:** the prompt, rules and code stay as they are in commit `84549ea`, whatever the
  results are.
- **Local model:** `qwen3.5:9b` runs three times on the set-aside articles r02, r03 and r09.
  All three runs are reported. The headline is the total across the three.
- **Small test:** they hold only 7 facts, so one mistake moves a run by about 14 points.
- **Results:** in [final test](final-test.md), added afterwards.
- **Comparison:** Claude runs once on all 10 real articles with the same prompt, rules and
  script checks. The prompt was tuned for qwen, not for Claude.

## 2026-12-31: Tuned on the 7 real articles, two rounds

Round 1 is kept. These are tuning scores, so they are not a fair test of new articles.

| Facts | Correct | Found |
|---|---|---|
| Untuned (official) | 80.0% (16 of 20) | 88.9% (16 of 18) |
| Round 1 (kept) | 100% (16 of 16) | 88.9% (16 of 18) |
| Round 2 (dropped) | 88.9% (16 of 18) | 88.9% (16 of 18) |

- **Capacity:** the model lists every MW figure with a quote and what it covers. The script
  picks the one that matches the status. Two possible matches, "at least", or a range: blank.
- **Merging:** entries with the same developer and town are one site. If any part is
  operating, the site is operating. Known limit: two truly separate sites that share both
  are merged too.
- **Status:** `cancelled` means withdrawn, rejected or over. If the article says the project is
  on hold or paused, it keeps the stage it had before.
- **Names:** a property owner is not a developer. An industrial or business park is a place.
- **Round 2** asked for the owner by name and a quote for the developer. It fixed one name
  but added wrong facts, on real and practice articles.
- **The model varies between runs,** even with the same prompt and seed. Four practice runs of
  round 1 on 01 to 07 were all 100% correct, but found 100% once and 95% three times.

## 2026-12-31: First run on real news

- **Official untuned result:** facts 80.0% correct (16 of 20) and 88.9% found (16 of 18) on
  7 real articles. `qwen3.5:9b`, one run on 2026-12-31. It missed the 95% target and passed
  the 80% one. Later scores on these 7 are tuning scores and do not replace it.
- **Article r05 supports both readings,** `proposed` and `cancelled`. The owner kept the
  answer already in the private key.

## 2026-12-31: Chosen by the owner before any run on real articles

- **The 95% and 80% targets apply to facts only.** Site names and the strict score are
  reported beside them, with no pass mark. No real article had been run when this was
  decided. The practice result was judged on the strict score, and that does not change.
- **No town in the article:** use the developer plus the place it does give, such as a lake,
  business park or county. Before, such a site had no name and its row was dropped.

Older choices are in [practice run decisions](practice-decisions.md) and
[first decisions](first-decisions.md).
