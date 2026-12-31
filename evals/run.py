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


def ask(config, prompt, mode):
    messages = [{"role": "user", "content": prompt}]
    if mode == "harness":
        rules = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        messages.insert(0, {"role": "system", "content":
                            rules + "\nUse read_file and list_dir to open files in this repo."})
    stats = {"input": 0, "output": 0, "files": []}
    for _ in range(MAX_TURNS):
        reply = call(config, messages, TOOLS if mode == "harness" else None)
        usage = reply.get("usage") or {}
        stats["input"] += usage.get("prompt_tokens") or 0
        stats["output"] += usage.get("completion_tokens") or 0
        message = reply["choices"][0]["message"]
        calls = message.get("tool_calls") or []
        if not calls:
            messages.append({"role": "assistant", "content": message.get("content") or ""})
            return message.get("content") or "", stats, messages
        messages.append({"role": "assistant", "content": message.get("content") or "",
                         "tool_calls": calls})
        for item in calls:
            function = item["function"]
            stats["files"].append(f"{function['name']} {function.get('arguments')}")
            messages.append({"role": "tool", "tool_call_id": item.get("id", ""),
                             "content": use_tool(function["name"], function.get("arguments"))})
    return "", stats, messages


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
        return ["no answer"]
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
            script.write_text(code, encoding="utf-8")
            try:
                # An empty environment keeps API keys away from generated code.
                done = subprocess.run([sys.executable, "-I", str(script)], cwd=folder, env={},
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
    for model, task, mode, result, tokens_in, tokens_out, _ in rows:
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
    parser.add_argument("--mode", action="append", choices=["bare", "harness"])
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

    rows, raw = [], []
    for name in args.model:
        for task_name in args.task or tasks:
            task = tasks[task_name]
            if "python_tests" in task and not args.allow_code:
                print(f"skipped {task_name}: needs --allow-code")
                continue
            for mode in args.mode or ["bare", "harness"]:
                passed = tokens_in = tokens_out = 0
                started = time.time()
                for run in range(args.runs):
                    try:
                        answer, stats, messages = ask(models[name], task["prompt"], mode)
                    except urllib.error.HTTPError as error:
                        sys.exit(f"{name}: HTTP {error.code}: {error.read().decode(errors='replace')[:500]}")
                    except (urllib.error.URLError, TimeoutError) as error:
                        sys.exit(f"{name}: cannot reach {models[name]['base_url']}: {error}")
                    failed = score(task, answer)
                    passed += not failed
                    tokens_in += stats["input"]
                    tokens_out += stats["output"]
                    raw.append({"model": name, "task": task_name, "mode": mode, "run": run + 1,
                                "failed": failed, "stats": stats, "messages": messages})
                    print(f"{name:8} {task_name:16} {mode:8} {'pass' if not failed else 'FAIL'}"
                          f"  {'; '.join(failed)[:140]}")
                rows.append((models[name]["model"], task_name, mode, f"{passed}/{args.runs}",
                             tokens_in // args.runs, tokens_out // args.runs,
                             f"{(time.time() - started) / args.runs:.1f}"))
    if not rows:
        sys.exit("Nothing ran.")

    table = ["| Model | Task | Mode | Passed | Tokens in | Tokens out | Seconds |",
             "|---|---|---|---|---|---|---|"]
    table += ["| " + " | ".join(map(str, row)) + " |" for row in rows]
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    (HERE / "results" / "raw").mkdir(parents=True, exist_ok=True)
    summary = HERE / "results" / f"{stamp}.md"
    summary.write_text(f"# Eval run {stamp}\n\nTokens and seconds are averages per run.\n\n"
                       + "\n".join(table) + "\n", encoding="utf-8")
    (HERE / "results" / "raw" / f"{stamp}.json").write_text(json.dumps(raw, indent=2), encoding="utf-8")
    print("\n" + "\n".join(table) + f"\n\nSaved {summary.relative_to(ROOT)}\n")
    compare(rows, args.save_baseline)


if __name__ == "__main__":
    main()
