#!/usr/bin/env python3
"""Run the same tasks on different models and score them with code. See README.md."""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MAX_TURNS = 10
MAX_FILE = 12000
MODES = ["bare", "harness", "guided"]

TOOLS = [
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a text file in this repo.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string", "description": "Path from the repo root, like kb/index.md"}}}}},
    {"type": "function", "function": {
        "name": "list_dir",
        "description": "List a folder in this repo.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string", "description": "Folder from the repo root. Use . for the root"}}}}},
]


def use_tool(name, arguments):
    try:
        args = json.loads(arguments or "{}") if isinstance(arguments, str) else arguments
        path = (ROOT / str(args["path"]).lstrip("/")).resolve()
        parts = path.relative_to(ROOT).parts
    except (ValueError, KeyError, TypeError):
        return "Error: give a path inside this repo."
    # Hide the answers, git internals and anything that could hold a secret.
    if parts and (parts[0] == "evals" or any(p.startswith(".") for p in parts)):
        return "Error: that path is not available."
    if name == "read_file":
        if not path.is_file():
            return "Error: no such file."
        return path.read_text(encoding="utf-8", errors="replace")[:MAX_FILE]
    if name == "list_dir":
        if not path.is_dir():
            return "Error: no such folder."
        return "\n".join(sorted(
            p.name + ("/" if p.is_dir() else "") for p in path.iterdir()
            if not p.name.startswith(".") and p != HERE))
    return f"Error: unknown tool {name}."


def call(config, messages, tools):
    body = {"model": config["model"], "messages": messages, "max_tokens": 8000}
    if tools:
        body["tools"] = tools
    headers = {"Content-Type": "application/json"}
    if config.get("api_key_env"):
        headers["Authorization"] = "Bearer " + os.environ[config["api_key_env"]]
    request = urllib.request.Request(
        config["base_url"].rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)


def opening(task, mode):
    """The first messages: the prompt alone, plus the rules, plus the pages a planner would name."""
    messages = [{"role": "user", "content": task["prompt"]}]
    if mode != "bare":
        rules = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        messages.insert(0, {"role": "system", "content":
                            rules + "\nUse read_file and list_dir to open files in this repo."})
    if mode == "guided":
        pages = "\n\n".join(f"--- {p} ---\n{(ROOT / p).read_text(encoding='utf-8')}"
                            for p in task["pages"])
        messages[-1]["content"] += f"\n\nThese pages are already open for you:\n\n{pages}"
    return messages


def ask(config, messages, mode, stats):
    """Let the model read files until it answers. Adds to messages and stats."""
    opened = set()
    for turn in range(MAX_TURNS):
        reply = call(config, messages, TOOLS if mode != "bare" else None)
        usage = reply.get("usage") or {}
        stats["input"] += usage.get("prompt_tokens") or 0
        stats["output"] += usage.get("completion_tokens") or 0
        message = reply["choices"][0]["message"]
        calls = message.get("tool_calls") or []
        if not calls:
            messages.append({"role": "assistant", "content": message.get("content") or ""})
            return message.get("content") or ""
        messages.append({"role": "assistant", "content": message.get("content") or "",
                         "tool_calls": calls})
        for item in calls:
            function = item["function"]
            wanted = f"{function['name']} {function.get('arguments')}"
            stats["files"].append(wanted)
            if turn >= MAX_TURNS - 3:
                content = "Reading limit reached. Answer now with what you have."
            elif wanted in opened:
                content = "You already opened this. Its contents are above. Do not open it again."
            else:
                content = use_tool(function["name"], function.get("arguments"))
            opened.add(wanted)
            messages.append({"role": "tool", "tool_call_id": item.get("id", ""), "content": content})
    return ""


def json_values(text):
    """Every JSON array or object in the text."""
    decoder, i = json.JSONDecoder(), 0
    while i < len(text):
        if text[i] in "[{":
            try:
                value, i = decoder.raw_decode(text, i)
                yield value
                continue
            except ValueError:
                pass
        i += 1


def score(task, answer):
    """Return a list of failed checks. Empty means pass."""
    answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S)
    if not answer.strip():
        return ["no answer (kept reading files, or stopped early)"]
    failed = [f"missing: {s}" for s in task.get("contains", []) if s not in answer]
    failed += [f"no match: {p}" for p in task.get("regex", []) if not re.search(p, answer)]
    if "json_equals" in task and task["json_equals"] not in list(json_values(answer)):
        failed.append("JSON does not match")
    if "python_tests" in task:
        block = re.search(r"```(?:python|py)?\s*\n(.*?)```", answer, re.S)
        code = (block.group(1) if block else answer) + "\n\n" + task["python_tests"]
        code += "\nprint('ALL-TESTS-RAN')\n"
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "check.py"
            script.write_text(f"import os; os.chdir({folder!r})\n" + code, encoding="utf-8")
            try:
                # An empty environment keeps API keys away from generated code.
                # Without cwd and with close_fds=False, Python uses posix_spawn. A plain fork can
                # hang on macOS before the timeout starts.
                done = subprocess.run([sys.executable, "-I", str(script)], env={}, close_fds=False,
                                      capture_output=True, text=True, timeout=10)
                if done.returncode or "ALL-TESTS-RAN" not in done.stdout:
                    failed.append("tests failed: " + (done.stderr.strip().splitlines() or ["?"])[-1])
            except subprocess.TimeoutExpired:
                failed.append("tests timed out")
    return failed


def compare(rows, save):
    """Print how each row differs from the saved baseline, then save if asked."""
    path = HERE / "baseline.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    for model, task, mode, result, _, tokens_in, tokens_out, _ in rows:
        passed, runs = map(int, result.split("/"))
        now, key = {"passed": passed, "runs": runs, "tokens": tokens_in + tokens_out}, f"{model} {task} {mode}"
        old = saved.get(key)
        if old and not save:
            change = now["passed"] / now["runs"] - old["passed"] / old["runs"]
            tokens = now["tokens"] / old["tokens"] - 1 if old["tokens"] else 0
            verdict = ("better" if change > 0 else "worse" if change < 0 else
                       "better" if tokens <= -0.05 else "worse" if tokens >= 0.05 else "same")
            print(f"{verdict:7} {key}: passed {old['passed']}/{old['runs']} -> {result}, "
                  f"tokens {tokens:+.0%}")
        saved[key] = now
    if save:
        path.write_text(json.dumps(saved, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("Saved evals/baseline.json")
    if min(int(row[3].split("/")[1]) for row in rows) < 10:
        print("Fewer than 10 runs each: treat differences as hints, not proof.")


def main():
    models = json.loads((HERE / "models.json").read_text())
    tasks = {p.stem: json.loads(p.read_text(encoding="utf-8"))
             for p in sorted((HERE / "tasks").glob("*.json"))}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True, choices=models)
    parser.add_argument("--task", action="append", choices=tasks)
    parser.add_argument("--mode", action="append", choices=MODES)
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--save-baseline", action="store_true",
                        help="record these results to compare later runs against")
    parser.add_argument("--allow-code", action="store_true",
                        help="run Python written by the model on this machine")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    for name in args.model:
        key = models[name].get("api_key_env")
        if key and not os.environ.get(key):
            sys.exit(f"Set {key} to use '{name}'.")

    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    (HERE / "results" / "raw").mkdir(parents=True, exist_ok=True)
    log = HERE / "results" / "raw" / f"{stamp}.json"
    raw, finished = [], False
    try:
        for record in run_all(args, models, tasks):
            raw.append(record)
            log.write_text(json.dumps(raw, indent=2), encoding="utf-8")  # keep every run
        finished = True
    except KeyboardInterrupt:
        print("\nStopped early. Showing the runs that finished.")
    if not raw:
        sys.exit("Nothing ran.")

    rows = summarize(raw)
    table = ["| Model | Task | Mode | Passed | After one retry | Tokens in | Tokens out | Seconds |",
             "|---|---|---|---|---|---|---|---|"]
    table += ["| " + " | ".join(map(str, row)) + " |" for row in rows]
    summary = HERE / "results" / f"{stamp}.md"
    summary.write_text(f"# Eval run {stamp}\n\nTokens and seconds are averages per run.\n\n"
                       + "\n".join(table) + "\n", encoding="utf-8")
    print("\n" + "\n".join(table) + f"\n\nSaved {summary.relative_to(ROOT)}\n")
    if args.save_baseline and not finished:
        print("Baseline not saved, because the run was stopped early.")
    compare(rows, args.save_baseline and finished)


def run_all(args, models, tasks):
    """Do every run in turn, yielding a record of each one."""
    for name in args.model:
        for task_name in args.task or tasks:
            task = tasks[task_name]
            if "python_tests" in task and not args.allow_code:
                print(f"skipped {task_name}: needs --allow-code")
                continue
            for mode in args.mode or MODES:
                if mode == "guided" and not task.get("pages"):
                    continue
                for run in range(args.runs):
                    started = time.time()
                    stats = {"input": 0, "output": 0, "files": []}
                    messages = opening(task, mode)
                    second = None
                    try:
                        failed = score(task, ask(models[name], messages, mode, stats))
                        if failed and task.get("retry"):
                            messages.append({"role": "user", "content":
                                             "The check failed: " + "; ".join(failed) +
                                             "\nFix it. Reply with only the corrected answer."})
                            second = score(task, ask(models[name], messages, mode, stats))
                    except urllib.error.HTTPError as error:
                        sys.exit(f"{name}: HTTP {error.code}: {error.read().decode(errors='replace')[:500]}")
                    except (urllib.error.URLError, TimeoutError) as error:
                        sys.exit(f"{name}: cannot reach {models[name]['base_url']}: {error}")
                    print(f"{name:8} {task_name:16} {mode:8} {run + 1:>2}/{args.runs} "
                          f"{'pass' if not failed else 'FAIL'}  {'; '.join(failed)[:140]}"
                          + ("" if second is None else "  -> fixed on retry" if not second
                             else "  -> still failing"), flush=True)
                    yield {"model": models[name]["model"], "task": task_name, "mode": mode,
                           "run": run + 1, "failed": failed, "after_retry": second,
                           "can_retry": bool(task.get("retry")), "stats": stats,
                           "seconds": round(time.time() - started, 1), "messages": messages}


def summarize(raw):
    groups = {}
    for record in raw:
        groups.setdefault((record["model"], record["task"], record["mode"]), []).append(record)
    rows = []
    for key, runs in groups.items():
        n = len(runs)
        passed = sum(not r["failed"] for r in runs)
        repaired = sum(not r["failed"] or r["after_retry"] == [] for r in runs)
        rows.append((*key, f"{passed}/{n}", f"{repaired}/{n}" if runs[0]["can_retry"] else "-",
                     sum(r["stats"]["input"] for r in runs) // n,
                     sum(r["stats"]["output"] for r in runs) // n,
                     f"{sum(r['seconds'] for r in runs) / n:.1f}"))
    return rows


if __name__ == "__main__":
    main()
