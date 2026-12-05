"""Job 4: learn from what went wrong. PostToolUse and PostToolUseFailure on Bash.

Each Bash call in the session is kept (redacted, short) with a coarse goal (test, build, lint, install,
run) and whether it failed: a failure event, or output that shows a failure (a compound command such
as `npm test; echo "exit=$?"` exits 0 but still failed). The Stop hook then asks Claude for a fact
when a call failed and another call worked for the same goal (see on_stop.py).
"""
import os
from pathlib import Path
import re
import time

import ledger
import protect
import steps
import redact

# Word edges are letters only, so run_tests.py, test_tax.py and test:unit count as tests.
GOALS = [
    ("tests", r"(?<![a-z])(test|tests|spec|jest|pytest|unittest|vitest|mocha)(?![a-z])|node --test"),
    ("build", r"(?<![a-z])(build|compile|tsc|webpack)(?![a-z])"),
    ("lint", r"(?<![a-z])(lint|eslint|flake8|ruff|prettier)(?![a-z])"),
    ("install", r"(?<![a-z])(install|pip|poetry add|bundle)(?![a-z])|\bnpm i\b"),
    ("run", r"(?<![a-z])(start|serve|dev|run)(?![a-z])"),
]
# Case-sensitive where it matters: "13 passed, 0 failed" is a success, "1 failed" and FAILED are not.
FAILED_OUTPUT = re.compile(r"[Ee]xit(?:=| code:?\s*)[1-9]|npm ERR!|[Cc]ould not|[Cc]annot find|command not found|"
                           r"\b[1-9]\d* failed\b|\bFAILED\b|\b[Ff]ailure\b|\bfail [1-9]|\w*[Ee]rror:|Traceback")
MAX_CALLS = 20


VIEWERS = {"cat", "head", "tail", "less", "more", "ls", "grep", "rg", "echo", "printf", "sed", "awk", "find",
           "wc", "cd", "pwd", "true", "false", "test", "[",
           # reading git, or moving files about, isn't running anything toward a goal
           "git", "cp", "mv", "rm", "mkdir", "chmod", "touch", "diff", "which", "command", "type", "file", "stat"}


def split_unquoted(command):
    """The command's parts at &&, ||, ; and |, but never inside quotes: `grep "a\\|b"` is one part."""
    parts, current, quote, i = [], "", None, 0
    while i < len(command):
        ch = command[i]
        if quote:
            current += ch
            if ch == "\\" and quote == '"' and i + 1 < len(command):
                current += command[i + 1]
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "'\"":
            quote, current = ch, current + ch
        elif command.startswith(("&&", "||"), i):
            parts.append(current)
            current, i = "", i + 2
            continue
        elif ch in ";|":
            parts.append(current)
            current = ""
        else:
            current += ch
        i += 1
    parts.append(current)
    return parts


def runners(command):
    """(goal, [commands]): the parts of a command that run something toward its most specific goal
    (tests before build, lint, install, run), each with the `cd` and setup steps written before it, e.g.
    `./scripts/devdb.sh start && cd service && python3 run_tests.py`. Viewing a file (cat scripts/e2e.js)
    isn't running it; echo and redirections (2>&1) are dropped."""
    segments = []
    for segment in split_unquoted(command):
        segment = re.sub(r"\s*\d?>>?\s*&?\S+", "", segment).strip()
        if segment:
            segments.append(segment)
    goals = [goal_of(s) for s in segments]
    ranked = [name for name, _ in GOALS if name in goals]
    if not ranked:
        return None, []
    goal, found, context = ranked[0], [], []
    for segment, its_goal in zip(segments, goals):
        if its_goal == goal:
            found.append(" && ".join(context + [segment]))
        elif segment.split()[0] not in VIEWERS or segment.startswith("cd "):
            context.append(segment)  # where and how the goal's command runs: a cd, a variable, a setup step
    return goal, found


def goal_of(segment):
    words = segment.split()
    if not words or words[0] in VIEWERS or re.match(r"(export\s+)?[A-Z_][A-Z0-9_]*=", segment):
        return None
    for name, pattern in GOALS:
        if re.search(pattern, segment, re.I):
            return name
    return None


def relative(command, project):
    """The command with the project's absolute path made relative, so a kept command works next time."""
    roots = {str(project), str(project.resolve()), os.environ.get("CLAUDE_PROJECT_DIR", "")}
    roots |= {r.removeprefix("/private") for r in roots if r.startswith("/private/")}  # macOS: /var is /private/var
    for root in sorted((r.rstrip("/") for r in roots if len(r) > 1), key=len, reverse=True):
        command = command.replace(root + "/", "").replace(root, ".")
    return command


def record_setup(project, data, command):
    """A command toward no goal that isn't just looking (e.g. ./scripts/devdb.sh start): kept, so a
    fact can say what had to run first."""
    words = command.split()
    if not words or words[0] in VIEWERS or data.get("hook_event_name") != "PostToolUse":
        return
    state = ledger.load_state(project, "bash.json") or {}
    if state.get("session") != data.get("session_id"):
        return  # only once a goal has been tried in this session
    secrets = redact.known_secrets(project)
    state["calls"] = (state["calls"] + [{"time": time.time(), "goal": None, "failed": False,
                                         "command": redact.redact(command, secrets)[:200], "commands": []}])[-MAX_CALLS:]
    ledger.save_state(project, "bash.json", state)


def after_bash_rel(project, path):
    try:
        return str((Path(path) if Path(path).is_absolute() else Path(project) / path).resolve().relative_to(Path(project).resolve()))
    except ValueError:
        return str(path)


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    command = (data.get("tool_input") or {}).get("command", "")
    if data.get("hook_event_name") == "PostToolUse":
        for record in protect.unique(protect.hits(project, "Bash", data.get("tool_input") or {}, landed=True, session=data.get("session_id"))):
            protect.count_break(record)  # a Bash write to a protected file, or a forbidden command, went through
        written = protect.bash_writes(command, project)
        protect.touch(project, data.get("session_id"), [after_bash_rel(project, w) for w in written])
        if any(w.endswith(("CLAUDE.md", "CLAUDE.local.md")) or w.lstrip("./").startswith(".claude") for w in written):
            redact.sweep(project)  # a shell write to memory goes through the filter too
    steps.remember(project, data.get("session_id"), redact.redact(relative(command, project), redact.known_secrets(project)))
    what, segments = runners(relative(command, project))
    if not what:
        record_setup(project, data, relative(command, project))
        return
    if data.get("hook_event_name") == "PostToolUseFailure":
        failed, output = True, str(data.get("error") or "")
    else:
        response = data.get("tool_response") or {}
        output = f"{response.get('stdout', '')}\n{response.get('stderr', '')}"
        failed = bool(FAILED_OUTPUT.search(output))
    secrets = redact.known_secrets(project)
    lines = [l.strip() for l in output.splitlines() if l.strip() and not l.strip().startswith(">")]
    reasons = [l for l in lines if FAILED_OUTPUT.search(l) and not re.match(r"exit(\s*code|=|:)", l, re.I)][:3]
    reason = "; ".join(reasons) or (lines[0] if lines else "")
    state = ledger.load_state(project, "bash.json") or {}
    if state.get("session") != data.get("session_id"):
        state = {"session": data.get("session_id"), "calls": [], "asked": False}
    state["calls"] = (state["calls"] + [{"time": time.time(), "goal": what, "failed": failed,
                                         "command": redact.redact(segments[0], secrets)[:200],
                                         "commands": [redact.redact(c, secrets)[:200] for c in segments],
                                         "reason": redact.redact(reason, secrets)[:200]}])[-MAX_CALLS:]
    ledger.save_state(project, "bash.json", state)


if __name__ == "__main__":
    ledger.safely(main)
