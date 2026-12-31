# Evals

Runs the same tasks on different models and scores them with code. This answers two
questions:

- **Do the files help?** Compare `bare` (the prompt alone) with `harness` (the prompt
  plus `AGENTS.md` and a tool to read files in this repo). `guided` also hands over the
  pages a planner would name, as `scripts/next_task.py` does.
- **Can this task move to a local model?** Compare `local` with `cloud`.

## Run

Set your models in `models.json`. Any OpenAI-compatible endpoint works, including
Ollama and LM Studio. Keys come from environment variables and are never written down.

```
python3 evals/run.py --model local --runs 3
python3 evals/run.py --model local --model cloud --runs 10 --allow-code
python3 evals/run.py --model local --task kb-page --mode harness
```

- `--allow-code` runs Python that the model wrote, on your machine, in a temp folder
  with a 10 second limit. That is not a sandbox. Without the flag, those tasks are
  skipped.
- Cloud runs cost money. Start with `--runs 1`.
- Summaries go to `results/`. Full transcripts go to `results/raw/`, which git ignores.

## Test a change to the files

Save a baseline, change a page, and run again. The runner says whether each task got
better or worse. See [Test the library](../kb/library-science/test-the-library.md).

## Add a task

Add a JSON file to `tasks/`. Use real work that you want to offload.

| Field | Meaning |
|---|---|
| `prompt` | What the model is asked |
| `contains` | Strings the answer must include (upper and lower case count) |
| `regex` | Patterns the answer must match |
| `json_equals` | The answer must contain this exact JSON value |
| `pages` | Pages to hand over in `guided` mode. Without it, that mode is skipped |
| `retry` | If true, a failed check is shown to the model once so it can fix its answer |
| `python_tests` | Code run after the model's function. Needs `--allow-code` |

Every check in a task must pass. The model cannot read `evals/`, so it cannot see the
answers.

`kb-page` and `new-project` depend on this repo's conventions, so `bare` should fail
them. The other three test the model itself.
