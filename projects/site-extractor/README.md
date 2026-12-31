# Site Extractor

Reads public news articles about data centers and pulls out four facts for each site: its
name, capacity in megawatts, status and county. It runs on a local model. A person
reviews the results, which are meant for the DataCenter Lens project. When an article does not clearly state a fact, it leaves a blank
instead of guessing.

The articles are not in this repo. `answers.csv` holds answers filled in by hand, used to
measure how often the model is right.

## Run it

Needs Python 3 and Ollama with `qwen3.5:9b`. Save each article as a `.txt` file outside this
repo, with its URL on the first line, then run this from `projects/site-extractor/`:

```
python3 src/extract.py <article folder> <output folder>
```

The results are in `output.csv` in the output folder.
