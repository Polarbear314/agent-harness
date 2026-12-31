---
name: wikify
description: Turns a PDF, website, docs folder, transcript or other source into small linked knowledge base pages that any model can use. Use when asked to wikify, break down, decompose or add a source to a kb, to turn a paper, course or manual into notes an agent can navigate, or to extend an existing kb with new material.
argument-hint: "[file, folder or URL] [project slug, optional]"
---

# Wikify a source

The result is a folder of short pages in a `kb/`. An agent should be able to open two or
three of them and answer a question without reading the original.

Run commands from the repo root. Page format: `kb/process/write-a-kb-page.md`.

## 0. Decide where it goes

- About one project: `projects/<slug>/kb/<topic>/`
- Useful to every project: `kb/<topic>/`
- Copyrighted, private or licensed for personal use only: not in a public repo. Tell the
  user, and offer a private location instead.

If a kb on this topic exists, extend it. Read its indexes first and match them.

## 1. Extract the whole source

```
python3 scripts/wiki.py extract <file, folder or URL>
```

Then read the reference for the source type:

| Source | Read |
|---|---|
| PDF | [references/pdf-sources.md](references/pdf-sources.md) |
| Website | [references/web-sources.md](references/web-sources.md) |
| Folder of docs | [references/doc-folder-sources.md](references/doc-folder-sources.md) |
| 50 or more files | [references/large-corpus.md](references/large-corpus.md) |
| Transcript or pasted text | Save it as a `.txt` file and extract that |

**Read all the extracted text before planning.** Take long sources in chunks. A plan made
from a summary or the first few pages leaves gaps that sound confident.

## 2. Plan by idea

Do not split by page or by length. List the questions someone would bring to this source.
Each question becomes one page.

- Could someone guess what is on the page from its file name?
- Two unrelated ideas on one page: split it. Two pages on the same idea: merge them.
- Name folders after what is in the source, such as `concepts/`, `methods/`, `results/`.

A long paper often gives 20 to 40 pages in 4 to 6 folders. A short document gives 6 to 10.
Three good pages beat fifteen that only make sense together. If the order matters, as in
a contract or a tutorial, keep it in one page or in numbered pages.

Show the user the list of folders and pages, one line each. Wait for a yes if it is more
than about 10 pages.

## 3. Write the pages

- Keep numbers, definitions, formulas, code and commands exactly as they are. Copy tables
  that matter as markdown tables.
- Explain in your own words. Keep quotes short, and mark them as quotes.
- Each page must make sense alone. Link to pages it depends on.
- Say where each fact came from, like `(p. 12)`. End with `Source:` and the title or URL.
- If the source is unclear or contradicts itself, say so on the page. Do not smooth it over.
- Keep what the source says apart from what you conclude. Label your conclusions.
- Use the words people will search for in the title and description. Add specialist terms
  to `kb/prompting/domain-terms.md` if they would make future prompts more precise.

For many pages, write one folder at a time. Parallel subagents can each take a folder if
you give them the plan and the extracted text. The main session writes the indexes.

## 4. Connect them

```
python3 scripts/wiki.py index <the new folder>
```

This adds missing pages to each `index.md`. Then link the new folder from the index above
it, and link related pages that already existed in both directions. If it belongs to a
project, add a row to that project's `AGENTS.md` saying when to read it.

## 5. Check

```
python3 scripts/wiki.py verify <the new folder> .cache/sources/<name>.txt
python3 scripts/lint_kb.py
```

`verify` lists every number and quote that is not in the source. Fix each one, or label it
as your own calculation. Then compare five random claims with the source by eye, because
a real number can still be attached to the wrong thing.

Last, write three questions a user would ask and run
`python3 scripts/library.py find "<question>"` on each, with `--project <slug>` if it
applies. If the right page is missing, improve its title or description. For the root
`kb/`, add the questions to `kb/library-science/retrieval-tests.json`.

## 6. Report

Say how many pages you made, what you left out and why, and anything the extraction could
not read, such as figures or scanned pages.

## When the source changes

Extract the new version and compare it with the old text. Update only the pages it
affects, and retire the ones it makes wrong (`kb/library-science/retire-a-page.md`).
