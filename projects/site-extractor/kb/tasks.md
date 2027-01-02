---
type: "Reference"
title: "Site Extractor tasks"
description: "Small tasks, each marked for a cloud or local model, with a check."
tags: ["tasks"]
timestamp: "2026-12-31"
---

# Tasks

Do them in order. Status is `open` or `done`. `Pages` is optional: paths from the
repo root, printed with the task. Copy this shape for each new task:

```
## 2. Short name
Model: local
Status: open
Files: src/parse.py, tests/test_parse.py
Pages: kb/deployment/verify.md
Do: What to change, and what the result looks like.
Check: python3 -m unittest tests.test_parse
```

Run every check from `projects/site-extractor/`.

## 1. Finish the spec with the owner
Model: cloud
Status: done
Files: kb/spec.md, kb/extraction-rules.md, kb/decisions.md
Do: Ask the owner each open TODO in the spec and the extraction rules, and confirm the proposed defaults in decisions. Write in the answers.
Check: grep -n TODO kb/spec.md kb/extraction-rules.md prints nothing, and the owner agrees with both pages

## 2. Write the scorer's tests
Model: cloud
Status: done
Files: tests/test_score.py
Pages: projects/site-extractor/kb/spec.md, projects/site-extractor/kb/decisions.md
Do: Write unittest tests for src/score.py, which does not exist yet. Use made-up rows only. Cover a right value, a wrong value, a missed value, a value filled in where the answer is blank, site names that differ only in capitals or punctuation, an unmatched name, an article with no sites, and separate numbers for the set-aside articles. State the function names and return values in a comment at the top of the file.
Check: python3 -m py_compile tests/test_score.py

## 3. Write the scorer
Model: local
Status: done
Files: src/score.py, tests/test_score.py
Pages: projects/site-extractor/kb/decisions.md
Do: Write src/score.py so every test passes, using only the Python standard library. Usage is `python3 src/score.py answers.csv <model output CSV> holdout.txt`. The comment at the top of tests/test_score.py gives every function and the exact lines to print. Do not change the tests.
Check: python3 -m unittest tests.test_score

## 4. Write the extractor
Model: cloud
Status: done
Files: src/extract.py, tests/test_extract.py
Pages: projects/site-extractor/kb/extraction-rules.md, projects/site-extractor/kb/decisions.md
Do: Write src/extract.py. It takes an article folder and an output folder, refuses either one if it is inside this repo, sends each article with the extraction rules to `qwen3.5:9b` through Ollama, and writes the CSV. It blanks any status not on the list, any capacity that is not a number, and any value whose quote is not in the article. Test with made-up articles and a fake model reply.
Check: python3 -m unittest tests.test_extract

## 5. Check the owner's answers
Model: cloud
Status: done
Files: answers.csv, holdout.txt
Do: Both files now hold the made-up practice set described in kb/decisions.md. Only report format problems. Never add or change an answer.
Check: answers.csv has 10 different article names, holdout.txt lists 3 of them, and every status is blank or on the list in kb/extraction-rules.md

## 6. Tune on the other 7 articles
Model: cloud
Status: done
Files: src/extract.py, kb/extraction-rules.md
Do: Run the extractor on the 7 articles that are not set aside, and read the scorer's "Tuning articles" line. Fix the prompt or the rules page behind each error. Do not run or open the 3 set-aside articles.
Check: the scorer shows at least 95% and at least 80% on the 7 articles

## 7. Final score
Model: cloud
Status: done
Files: kb/handoff.md
Do: Run the extractor once on all 10 articles. Record both percentages for all 10 and for the 3 set aside, with the model name and date.
Check: the scorer shows at least 95% and at least 80% on all 10, and kb/handoff.md has all four numbers
Note: Run once on 2026-12-31. The check failed: 88.5% correct on all 10, below 95%. Results are in kb/handoff.md. Do not run it again on this practice set. Closed by the owner with the check still failed. Task 8 replaced it.

## 8. Test on real news
Model: cloud
Status: done
Files: kb/final-test.md, kb/decisions.md
Do: Run on 7 real articles untuned, tune on them for at most two rounds, then run three times on 3 set-aside articles.
Check: kb/decisions.md has the untuned and tuned scores, and kb/final-test.md has the set-aside scores

## 9. Test on new articles
Model: cloud
Status: done
Files: kb/new-articles-test.md
Do: Only if the owner reopens the project. The owner supplies new articles and answers, kept outside this repo. Run once with no changes. This is also the first real test of the crypto mining rule.
Check: the scorer's "Facts" lines show at least 95% correct and at least 80% found
Note: Run once on 2026-12-31. The check failed: 68.0% correct and 66.7% found. Results are in kb/new-articles-test.md.

## 10. Version 2: only the sites an article is about
Model: cloud
Status: done
Files: src/extract.py, src/score.py, kb/extraction-rules.md, kb/decisions.md
Do: Follow the version 2 plan in kb/decisions.md. Tune on the 22 tuning articles for at most three rounds, keep the best, freeze it in a commit, then run once on the 10 held-back articles. Never open the held-back articles or their answers.
Check: kb/ has every round's scores, the held-back scores and the frozen commit
Note: Done on 2026-12-31. The held-back run met the correct target (95.0%) and missed the found target (48.7%). Results are in kb/version-2-held-back.md.
