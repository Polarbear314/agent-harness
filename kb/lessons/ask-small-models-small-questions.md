---
type: "Lesson"
title: "Ask small models small questions"
description: "A local model keeps breaking extraction rules after they are reworded. Ask it smaller questions and let a script apply the rules."
tags: ["models", "prompting", "routing"]
timestamp: "2026-12-31"
---

# Ask small models small questions

## What happened

`qwen3.5:9b` pulled site names, capacity, status and county out of 7 made-up news articles.
It broke rules it had been given: it recorded a gas plant's 180 MW as a data center's
capacity, used a neighboring county, and built site names wrongly.

| Change | Values correct | Values found |
|---|---|---|
| First try | 63.6% (14 of 22) | 70.0% (14 of 20) |
| Rules and prompt reworded | 64.7% (11 of 17) | 55.0% (11 of 20) |
| Smaller questions, script applies the rules | 76.2% (16 of 21) | 80.0% (16 of 20) |
| Same, with stricter script checks | 95.0% (19 of 20) | 95.0% (19 of 20) |

It did much worse on 3 articles kept out of tuning: 50.0% correct (3 of 6) and 42.9% found
(3 of 7). One wrong site name caused three of those misses. A quote ending in "..." caused
the other.

## Why

Not proven: each version was scored once, and each changed several things. The model seemed
able to read a fact but not to apply several rules to it at once.

## Rule

Ask the model for the parts, and let a script apply the rule. For example, ask for the
project name, developer and town, and build the site name in code. Ask "what does this MW
figure measure?" and let code blank it if the answer is a power plant. Then test on examples
you did not tune on, because the tuning score will be too high.

Source: `projects/site-extractor`, runs of 2026-12-31
