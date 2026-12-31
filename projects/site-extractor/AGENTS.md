# Site Extractor: agent rules

The rules in the repo's root `AGENTS.md` also apply.

Site Extractor pulls data center facts (site name, capacity in MW, status, county) out of
public news articles, using a local model. It is for the owner of DataCenter Lens. It does
not download articles, and it does not guess: a fact the article does not clearly state
is left blank.

## Read first

1. `kb/handoff.md`: where things stand and what to watch out for
2. `kb/tasks.md`: the work, in order, marked for a cloud or local model
3. `kb/extraction-rules.md`: before you extract anything or change the prompt
4. `kb/spec.md`: only if you need to know what the project must do
5. `kb/index.md`: everything else

## Commands

Run these from `projects/site-extractor/`. The extractor is not built yet.

- Install: TODO
- Run: TODO
- Test: `python3 -m unittest tests.test_score` (fails until task 3 is done)

## Rules for this project

- Never save article text, quotes from articles or raw model output in this repo. It is
  public. Do not write the private folder's path here either.
- Never fill in, correct or suggest a value in `answers.csv`. The owner does it by hand.
- Do not open the 3 set-aside articles or tune anything on them.
- Use made-up articles in tests and examples.
