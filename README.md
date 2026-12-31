# Agent Harness

A repo structure that lets different AI models, including open ones running on a
laptop, do reliable work from the same short markdown files. It also includes a
test runner that measures how close a local model gets to a cloud model.

The idea: put the knowledge and procedures in the repo and keep the model
swappable. Then measure which work can move to a cheaper model.

## How it works

```
AGENTS.md              rules and a "what to read first" table (every tool starts here)
CLAUDE.md              one line that imports AGENTS.md
START_HERE.md          the prompt to paste into a new session
kb/                    shared knowledge, one idea per page
  process/             how to start projects, write pages, end sessions
  models/              local setup, and which work goes to which model
  prompting/           precise words that replace vague ones
  deployment/          how to put something online and prove it works
  library-science/     how pages stay findable and true
  lessons/             mistakes we do not want to repeat
projects/
  _template/           copied by scripts/new_project.py
  <name>/              AGENTS.md, src/, and its own kb/ with a handoff
scripts/               work a script can do, so no model has to
evals/                 the same tasks run on any model, scored by code
```

The same files support three ways of working:

| Mode | Use it for | Guide |
|---|---|---|
| Cloud only | Urgent, large or unclear work | [cloud-only.md](kb/process/cloud-only.md) |
| Cloud plans, local does | Work that splits into small, checkable steps | [two-models.md](kb/process/two-models.md) |
| Local only | One kind of task that has already passed its eval | [what-to-offload.md](kb/models/what-to-offload.md) |

In Claude Code, `.claude/` adds a `reviewer` subagent, a `wikify` skill, and a hook that
asks for the knowledge base to be updated when code changes.

Four habits do most of the work:

1. **Small pages behind indexes.** An agent reads an index, then one or two
   pages. Small context matters more for small models.
2. **Scripts for repeatable steps.** Creating a project and checking links cost
   no tokens and come out the same every time.
3. **Lessons carried forward.** Each session ends by updating a handoff, so the
   next session, on any model, starts where the last one stopped.
4. **A tended library.** Tags come from one list, outdated pages are retired instead of
   left to mislead, and `scripts/library.py test` measures whether pages can be found.

## Setup

Needs Python 3.9+ and git. Nothing to install.

```
git config core.hooksPath .githooks    # check the knowledge base on each commit
python3 scripts/lint_kb.py
```

Then open the folder in your agent and paste the prompt in
[START_HERE.md](START_HERE.md).

To search files too big for a local model, clone
[FreeLAB](https://github.com/Polarbear314/freelab) next to this repo. See
[kb/models/large-files.md](kb/models/large-files.md).

To compare models, see [evals/README.md](evals/README.md).

The repo is also a normal folder of markdown, so it opens as an Obsidian vault.

## Results

A 9B open model (`qwen3.5:9b`) running on a 16 GB MacBook Pro, 10 runs per row, 2026-12-30:

| Task | Finds the page itself | Handed the page |
|---|---|---|
| Write a page in this repo's format | 6/10 | **10/10** |
| Answer from a written procedure | 5/10 | **10/10** |

**The model could use the knowledge, but could not reliably find it.** So the cloud model
names the pages when it plans, and a script hands them over with each task. On the first task
this also cut the tokens read by 88% (15,801 to 1,823).

Three tasks that need no page from the repo:

| Task | Passed | After one retry |
|---|---|---|
| Extract facts to JSON | 10/10 | not tried |
| Small Python function, checked by tests | 9/10 | 10/10 |
| Multi-step unit math | 10/10 | not tried |

What this does not show: the tasks are small, the setup was improved using these same tasks,
and no cloud model has been run on them yet. Results also vary. An earlier run the same day
scored 8/10 on extraction and 6/10 on Python.

## Credits

The structure is adapted from
[smeyerhuky/cc-harness](https://github.com/smeyerhuky/cc-harness) (MIT). See
[NOTICE.md](NOTICE.md) for the parts adapted from it. Pages
follow the [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3.
