# Agent rules

This repo holds projects plus the knowledge needed to work on them. Any model
should be able to do good work here by reading a few short files. Do not rely on
what you remember about a tool or convention if a page here covers it.

## Find what you need

1. Working on a project? Read `projects/<name>/AGENTS.md`, then
   `projects/<name>/kb/handoff.md`. For your next task, run `scripts/next_task.py`.
2. Need a procedure or a fact? Open `kb/index.md`, pick ONE section, open its
   `index.md`, then open only the page you need.
   Not sure which? Run `python3 scripts/library.py find "<question>"`.
3. Stop reading when you can answer. Two or three pages is normal. Never load
   the whole `kb/`, and never open the same file twice.

If your request matches a row below, open that page BEFORE you answer, even for a quick
question. This table only names the pages. It does not tell you what they say. Never say
you followed a page you did not open. If no row matches, just do the work.

| If you are about to, or are asked how to... | Open first |
|---|---|
| Create a project | `kb/process/start-a-project.md` |
| Write or edit a page in any `kb/` | `kb/process/write-a-kb-page.md` |
| Turn a PDF, site or transcript into pages | `kb/process/wikify-a-source.md` |
| Plan, do or review tasks shared with a local model | `kb/process/two-models.md` |
| Do a whole piece of work with a cloud model alone | `kb/process/cloud-only.md` |
| End a session | `kb/process/close-a-session.md` |
| Choose a model for a task | `kb/models/what-to-offload.md` |
| Read a file over 20,000 characters | `kb/models/large-files.md` |
| Deploy anything, or handle an API key | `kb/deployment/lifecycle.md`, `kb/deployment/secrets.md` |
| Tag, retire, merge or test pages | `kb/library-science/index.md` |
| Debug something that failed before | `kb/lessons/index.md` |

## Rules

- Use the scripts in `scripts/` when one fits. Do not redo their work by hand.
- Do one task at a time. Finish and check it before starting the next.
- Before you say a task is done, run its check and show the output. If there is
  no check, say so.
- If a fact is not in the repo or the user's message, say you do not know it.
  Do not invent file names, numbers, commands or sources.
- If the request has two reasonable meanings, ask one question.
- Put knowledge about one project in that project's `kb/`. Put knowledge that
  helps every project in the root `kb/`.
- Never commit secrets, `.env` files, or private notes. Assume this repo is public.

## Commands

```
python3 scripts/new_project.py <slug> "<Title>"   # create a project
python3 scripts/next_task.py <slug> local|cloud      # print your next task
python3 scripts/lint_kb.py                        # check every knowledge base
python3 scripts/wiki.py extract <file, folder or URL>  # get plain text from a source
python3 scripts/search_doc.py <file> "<question>"  # find passages in a big file
python3 evals/run.py --model local                # score a model on the tasks
```
