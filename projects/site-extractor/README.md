# Site Extractor

Reads public news articles about data centers and pulls out four facts for each site: its
name, capacity in megawatts, status and county. It reports only the site or sites an article
is about, not ones mentioned as background. It runs on a local model. A person
reviews the results, which are meant for the DataCenter Lens project. When an article does not
clearly state a fact, it is meant to leave a blank, but it does not always do so.

The articles are not in this repo. `answers.csv` holds the answers for a made-up
practice set, not for real news.

## How accurate it is

Version 2, the current version, ran once on 30 new real articles:

| Pairing of sites | Facts correct (target 95%) | Facts found (target 80%) |
|---|---|---|
| Scorer's own, official | 84.6% (55 of 65), missed | 85.9% (55 of 64), met |
| By hand, by an AI assistant | 93.8% (61 of 65), missed | 95.3% (61 of 64), met |

A person should check every row, above all the capacity figures. Roundups of many sites do not
work yet. Details are in [version 2 results](kb/version-2-results.md).

## Run it

Needs Python 3 and Ollama with `qwen3.5:9b`. Save each article as a `.txt` file outside this
repo, with its URL on the first line, then run this from `projects/site-extractor/`:

```
python3 src/extract.py <article folder> <output folder>
```

The results are in `output.csv` in the output folder.
