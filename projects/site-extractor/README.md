# Site Extractor

Reads public news articles about data centers and pulls out four facts for each site: its
name, capacity in megawatts, status and county. It runs on a local model. A person
reviews the results, which are meant for the DataCenter Lens project. When an article does not
clearly state a fact, it is meant to leave a blank, but it does not always do so.

The articles are not in this repo. `answers.csv` holds the answers for a made-up
practice set, not for real news.

## How accurate it is

It missed both targets on 32 new real articles: 68.0% of facts correct (102 of 150, target
95%) and 66.7% found (102 of 153, target 80%). A person should check every row. The answers
for that test are AI-checked only, not human-verified. Details are in
[the test page](kb/new-articles-test.md).

## Run it

Needs Python 3 and Ollama with `qwen3.5:9b`. Save each article as a `.txt` file outside this
repo, with its URL on the first line, then run this from `projects/site-extractor/`:

```
python3 src/extract.py <article folder> <output folder>
```

The results are in `output.csv` in the output folder.
