# Start here

Open this repo in your agent (Claude Code, Codex, Hermes, OpenCode) and paste one
of these.

## First session: set up a project

Use your cloud model for this one. Good pages written once are what the
smaller model will rely on later.

```
Read AGENTS.md, then kb/process/start-a-project.md.

I want to start a project: <one or two sentences>.

First interview me, one question at a time, until you know: who it is for, what
"done" looks like, what is out of scope, and which parts repeat often enough to
be a script or a small-model task. Five questions at most.

Then create the project with scripts/new_project.py, fill in its spec, AGENTS.md
and handoff from my answers, and run scripts/lint_kb.py. Mark anything I did not
answer as TODO. Do not guess.

Finish by writing the first three tasks in kb/tasks.md, as kb/process/two-models.md
describes.
```

## Option A: cloud model only

```
Read AGENTS.md, projects/<slug>/AGENTS.md, projects/<slug>/kb/handoff.md and
kb/process/cloud-only.md. Follow that process from spec to review for this:
<what you want>.
```

## Option B: cloud plans, local does

Three prompts, one for each step.

### Plan (cloud model)

```
Read AGENTS.md, projects/<slug>/AGENTS.md and kb/process/two-models.md. Plan the
next piece of work: <what you want>. Write it as tasks in projects/<slug>/kb/tasks.md.
Give the local model every task that has a real check. Run scripts/lint_kb.py.
```

### Do one task (local model)

Start a fresh session for each task.

```
Read AGENTS.md and kb/process/two-models.md. Run
python3 scripts/next_task.py <slug> local and do only that task. Run its check,
show me the output, and update its status.
```

### Review (cloud model)

```
Read AGENTS.md and kb/process/two-models.md. Review the local model's work in
projects/<slug>: read the git diff, rerun the checks, and handle any task that came
back. Then follow kb/process/close-a-session.md.
```

## Deploy

```
Read AGENTS.md, projects/<slug>/AGENTS.md and kb/deployment/lifecycle.md, plus the lessons
for this platform. Deploy projects/<slug> to <platform>. Show me the plan and how we would
undo it before you deploy. Afterwards, tell me exactly what you checked and what you could not.
```

## Turn a source into pages (cloud model)

```
Read AGENTS.md and .claude/skills/wikify/SKILL.md. Wikify <file or URL> into
projects/<slug>/kb. Show me the list of pages before you write them.
```

## Look after the library (cloud model, every few weeks)

```
Read AGENTS.md and kb/library-science/shelf-read.md. Do a shelf-read. Show me what you
would retire, merge, or move from a project into the shared kb, and why. Change nothing
until I agree.
```

## Turn a session into something reusable

Paste this at the end of a session that took too many tries.

```
Look back over this session. What did I ask first, and what did I end up with?
What could I have said at the start to get there directly? Which steps should be
a script next time? Propose at most three changes to this repo: a script, a KB
page or a lesson. Show me the changes before you write them.
```
