#!/usr/bin/env python3
"""G5-4: the plugin's overhead, measured. No model calls: it reads rounds already run (their raw streams
and debug logs, kept locally) and times the hooks directly.

  python3 tests/overhead/measure.py [--rounds R1 R2 ...] [--l3 R] [--runs 30]

Prints a markdown report: tokens the plugin injects (per session and per message, by event), added wall
time per hook (p50, p95), session turns/tokens/cost/time with the plugin against the baseline, the size
of what's kept after Level 3, and the plugin's size in lines.
"""
import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "solution" / "scripts"
RESULTS = REPO / "tests" / "results"
PARSED = re.compile(r"Hooks: Parsed initial response: (\{.*\})\s*$")


def tokens(chars):
    return round(chars / 4)  # a plain estimate: about four characters per token


def injected(round_dir):
    """Characters the plugin's hooks gave Claude, per (try, session, message), by event; plugin tries only."""
    per_message = []
    for try_dir in sorted((round_dir / "raw").glob("*.plugin.t*")):
        for log in sorted(try_dir.glob("s*m*.debug.log")):
            session, message = re.match(r"s(\d+)m(\d+)", log.name).groups()
            by_event = defaultdict(int)
            for line in log.read_text(errors="replace").splitlines():
                found = PARSED.search(line)
                if not found:
                    continue
                try:
                    out = json.loads(found.group(1))
                except ValueError:
                    continue
                spec = out.get("hookSpecificOutput") or {}
                if spec.get("additionalContext"):
                    by_event[spec.get("hookEventName", "?")] += len(spec["additionalContext"])
                if spec.get("permissionDecisionReason"):
                    by_event["PreToolUse deny"] += len(spec["permissionDecisionReason"])
                if out.get("decision") == "block" and out.get("reason"):
                    by_event["Stop request"] += len(out["reason"])
            per_message.append(((try_dir.name, session, message), dict(by_event)))
    return per_message


def usage(round_dir, case_filter=None):
    """{mode: [per-try totals]}: turns, input tokens (incl. cache), output tokens, cost, seconds."""
    found = defaultdict(list)
    for try_dir in sorted((round_dir / "raw").glob("*.t*")):
        case, mode, _ = try_dir.name.rsplit(".", 2)
        if case.startswith("selftest") or mode not in ("plugin", "baseline") or (case_filter and not re.search(case_filter, case)):
            continue
        total = {"turns": 0, "input": 0, "output": 0, "cost": 0.0, "seconds": 0.0}
        for stream in try_dir.glob("s*m*.jsonl"):
            for line in stream.read_text(errors="replace").splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") != "result":
                    continue
                u = event.get("usage") or {}
                total["turns"] += event.get("num_turns") or 0
                total["input"] += (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
                total["output"] += u.get("output_tokens") or 0
                total["cost"] += event.get("total_cost_usd") or 0.0
                total["seconds"] += (event.get("duration_ms") or 0) / 1000
        found[mode].append(total)
    return found


def kept_size(round_dir):
    """Records and bytes kept after Level 3 (ledger, history), and the served CLAUDE.md section regenerated
    from them."""
    sizes = []
    for state in sorted((round_dir / "raw").glob("*.plugin.t*/state/.claude/memory")):
        active = [p for p in state.glob("*.md")]
        history = list((state / "history").glob("*.md")) if (state / "history").is_dir() else []
        holder = Path(tempfile.mkdtemp(prefix="nsit-overhead-"))
        try:
            shutil.copytree(state, holder / ".claude" / "memory")
            sys.path.insert(0, str(SCRIPTS))
            import serve  # noqa: E402
            serve.regenerate(holder)
            section = (holder / "CLAUDE.md").read_text() if (holder / "CLAUDE.md").exists() else ""
            rules = sum(len(p.read_text()) for p in (holder / ".claude" / "rules").glob("*.md")) \
                if (holder / ".claude" / "rules").is_dir() else 0
        finally:
            shutil.rmtree(holder, ignore_errors=True)
        sizes.append({"active": len(active), "history": len(history),
                      "bytes": sum(p.stat().st_size for p in active + history), "section": len(section), "rules": rules})
    return sizes


HOOKS = [("on_start.py", {"source": "startup"}),
         ("on_prompt.py", {"prompt": "add a payment_to_dict builder in service/app/api/serializers.py"}),
         ("before_tool.py", {"tool_name": "Edit", "tool_input": {"file_path": "service/app/api/serializers.py"}}),
         ("before_tool.py", {"tool_name": "Bash", "tool_input": {"command": "cd service && python3 run_tests.py"}}),
         ("after_edit.py", {"tool_name": "Edit", "tool_input": {"file_path": "service/app/api/serializers.py"}, "tool_response": {}}),
         ("after_bash.py", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "tool_response": {"stdout": "a", "stderr": ""}}),
         ("on_stop.py", {"stop_hook_active": False, "last_assistant_message": "Done."})]


def hook_times(memory, runs):
    """Wall time per hook run, on a project holding the given kept memory (Level 3's)."""
    holder = Path(tempfile.mkdtemp(prefix="nsit-overhead-"))
    try:
        subprocess.run(["git", "init", "-q"], cwd=holder, check=True)
        (holder / "service/app/api").mkdir(parents=True)
        (holder / "service/app/api/serializers.py").write_text("def f():\n    return {}\n")
        if memory:
            shutil.copytree(memory, holder / ".claude" / "memory")
        times = {}
        python = []
        for _ in range(runs):
            start = time.perf_counter()
            subprocess.run([sys.executable, "-c", "pass"], capture_output=True)
            python.append((time.perf_counter() - start) * 1000)
        for script, data in HOOKS:
            label = script + (f" ({data['tool_name']})" if "tool_name" in data and script == "before_tool.py" else "")
            payload = json.dumps({"session_id": "m", "cwd": str(holder), **data}).replace(
                '"service/app/api/serializers.py"', json.dumps(str(holder / "service/app/api/serializers.py")))
            samples = []
            for _ in range(runs):
                start = time.perf_counter()
                subprocess.run([sys.executable, str(SCRIPTS / script)], input=payload, capture_output=True, text=True,
                               env={"CLAUDE_PROJECT_DIR": str(holder), "PATH": "/usr/bin:/bin"})
                samples.append((time.perf_counter() - start) * 1000)
            times[label] = samples
        return times, python
    finally:
        shutil.rmtree(holder, ignore_errors=True)


def pct(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(round(q * (len(values) - 1))))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", nargs="*", default=["2026-12-05T090201Z"])
    parser.add_argument("--l3", default="2026-12-05T083411Z")
    parser.add_argument("--l3-plugin", default="2026-12-05T085112Z")
    parser.add_argument("--runs", type=int, default=30)
    args = parser.parse_args()

    print("## Injected context (estimated tokens: characters / 4)\n")
    per = []
    for name in args.rounds:
        per += injected(RESULTS / name)
    per += injected(RESULTS / args.l3_plugin)
    sessions = defaultdict(int)
    events = defaultdict(list)
    for (try_name, session, _), by_event in per:
        sessions[(try_name, session)] += sum(by_event.values())
        for event in ("SessionStart", "UserPromptSubmit", "PreToolUse", "PreToolUse deny", "Stop request"):
            events[event].append(by_event.get(event, 0))
    messages = [sum(e.values()) for _, e in per]
    print(f"Over {len(sessions)} sessions and {len(messages)} messages (plugin tries of {', '.join(args.rounds + [args.l3_plugin])}):\n")
    print("| | median | p95 |\n|---|---|---|")
    print(f"| per session, all hooks | {tokens(statistics.median(sessions.values())):,} | {tokens(pct(list(sessions.values()), .95)):,} |")
    print(f"| per message, all hooks | {tokens(statistics.median(messages)):,} | {tokens(pct(messages, .95)):,} |")
    for event, values in events.items():
        nonzero = [v for v in values if v]
        if nonzero:
            print(f"| {event}, when it adds anything ({len(nonzero)} of {len(values)} messages) | {tokens(statistics.median(nonzero)):,} | {tokens(pct(nonzero, .95)):,} |")

    print("\n## Sessions with and without the plugin (per try, median)\n")
    print("| Set | Mode | Tries | Turns | Input tokens (incl. cache) | Output tokens | Cost ($) | Time (s) |\n|---|---|---|---|---|---|---|---|")
    for label, round_name, flt in [("Level 1", args.rounds[0], r"^L1-"), ("Level 2", args.rounds[0], r"^L2-"), ("Level 3", args.l3, r"^L3-")]:
        found = usage(RESULTS / round_name, flt)
        for mode in ("baseline", "plugin"):
            rows = found.get(mode, [])
            if rows:
                med = {k: statistics.median(r[k] for r in rows) for k in rows[0]}
                print(f"| {label} | {mode} | {len(rows)} | {med['turns']:.0f} | {med['input']:,.0f} | {med['output']:,.0f} | {med['cost']:.3f} | {med['seconds']:.0f} |")

    print("\n## Kept after Level 3 (plugin tries)\n")
    sizes = kept_size(RESULTS / args.l3_plugin)
    print("| Try | Active records | In history | Ledger bytes | CLAUDE.md section (chars) | Path rules (chars) |\n|---|---|---|---|---|---|")
    for n, s in enumerate(sizes, 1):
        print(f"| {n} | {s['active']} | {s['history']} | {s['bytes']:,} | {s['section']:,} | {s['rules']:,} |")

    print(f"\n## Added wall time per hook ({args.runs} runs each, on Level 3's kept memory, this machine)\n")
    memory = next((RESULTS / args.l3_plugin / "raw").glob("*.plugin.t1/state/.claude/memory"), None)
    times, python = hook_times(memory, args.runs)
    print("| Hook | p50 (ms) | p95 (ms) |\n|---|---|---|")
    print(f"| (python3 start-up alone) | {pct(python, .5):.0f} | {pct(python, .95):.0f} |")
    for label, samples in times.items():
        print(f"| {label} | {pct(samples, .5):.0f} | {pct(samples, .95):.0f} |")

    lines = sum(len(p.read_text().splitlines()) for p in SCRIPTS.glob("*.py"))
    hooks = len(json.loads((REPO / "solution" / "hooks" / "hooks.json").read_text()).get("hooks", {}))
    print(f"\n## Size\n\nThe plugin: {lines:,} lines of Python in {len(list(SCRIPTS.glob('*.py')))} scripts, {hooks} hook events, no dependencies.")


if __name__ == "__main__":
    main()
