---
type: "Reference"
title: "Domain terms"
description: "Swap vague words for specific ones so the model starts in the right field."
tags: ["prompting", "vocabulary"]
timestamp: "2026-12-30"
---

# Domain terms

A word with many meanings lets the model pick the wrong one. A specialist's word has
one meaning. When a model misreads a request, ask it which word misled it, then add
the better word here.

| Vague | Specific | When you mean |
|---|---|---|
| cost | latency | time |
| cost | price in USD | money |
| cost | token count | model usage |
| check it | run the tests and show the output | proof that it works |
| clean up | rename, delete unused code, change no behavior | a refactor |

Add rows only for words that caused a real mistake.

A word from another language works too, if it names the idea exactly. Put it in
parentheses after the English.
