# Large collections (about 50 files or more)

Writing every page by hand takes too long and too many tokens. Let scripts do the
copying, and use models only for judgment. This trades some quality for speed, so use it
only when the existing files are already divided sensibly. If they are disorganized or
repeat each other, plan the new structure by hand first.

## 1. Scaffold (script)

```
python3 scripts/wiki.py extract <folder>          # if they are PDFs, Word or HTML files
python3 scripts/wiki.py scaffold <folder of .md or .txt> <kb folder>
```

This makes one draft page for each file with the text unchanged and `description: "TODO"`.
After an extract, copy the texts you want out of `.cache/sources/` into their own folder
and scaffold that.

## 2. Fill in the details (many small jobs)

Split the pages into batches of 5 to 10, one batch per subagent or per local model task.
Give each this exact job:

> Edit only these files: <list>. For each one: replace the TODO description with one
> sentence saying when to open the page. Choose one to three tags from
> kb/library-science/vocabulary.json. Fix links so they point to pages in this kb. Remove
> the status line. Do not rewrite, shorten or reorganize the text.

Keep the job this narrow. Told only to "wikify these files", an agent will start
rewriting them.

This suits a local model, because the check is a script:
`python3 scripts/lint_kb.py` reports no errors and no TODO for those files.

## 3. Index and check (script)

```
python3 scripts/wiki.py index <kb folder>
python3 scripts/lint_kb.py
```

Then split the pages the linter calls too long, most used first. Run
`python3 scripts/library.py shelf-read` to find near-duplicates.
