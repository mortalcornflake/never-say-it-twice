"""Job 4: learn from what went wrong. PostToolUse and PostToolUseFailure on Bash.

Each Bash call in the session is kept (redacted, short) with a coarse goal (test, build, lint, install,
run) and whether it failed: a failure event, or output that shows a failure (a compound command such
as `npm test; echo "exit=$?"` exits 0 but still failed). The Stop hook then asks Claude for a fact
when a call failed and another call worked for the same goal (see on_stop.py).
"""
import re
import time

import ledger
import protect
import redact

GOALS = [
    ("tests", r"\b(test|tests|spec|jest|pytest|unittest|vitest|mocha)\b|node --test"),
    ("build", r"\b(build|compile|tsc|webpack|vite build)\b"),
    ("lint", r"\b(lint|eslint|flake8|ruff|prettier)\b"),
    ("install", r"\b(install|npm i|pip|poetry add|bundle)\b"),
    ("run", r"\b(start|serve|dev|run)\b"),
]
FAILED_OUTPUT = re.compile(r"exit(?:=| code:?\s*)[1-9]|npm ERR!|could not|cannot find|command not found|"
                           r"\bfailed\b|\bfailure\b|\bfail [1-9]|\berror:", re.I)
MAX_CALLS = 20


VIEWERS = {"cat", "head", "tail", "less", "more", "ls", "grep", "rg", "echo", "printf", "sed", "awk", "find",
           "wc", "cd", "pwd", "true", "false", "test", "["}


def runners(command):
    """(goal, [segments]): the parts of a command that run something toward its first goal, e.g.
    `node --test tests/` and `npm test` in `node --test tests/; echo "exit=$?"; npm test`. Viewing a
    file (cat scripts/e2e.js) isn't running it; redirections (2>&1) are dropped."""
    goal, segments = None, []
    for segment in re.split(r"&&|\|\||;|\|", command):
        segment = re.sub(r"\s*\d?>>?\s*&?\S+", "", segment).strip()
        words = segment.split()
        if not words or words[0] in VIEWERS:
            continue
        for name, pattern in GOALS:
            if re.search(pattern, segment, re.I) and (goal is None or name == goal):
                goal = name
                segments.append(segment)
                break
    return goal, segments


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    command = (data.get("tool_input") or {}).get("command", "")
    if data.get("hook_event_name") == "PostToolUse":
        for record in protect.unique(protect.hits(project, "Bash", data.get("tool_input") or {})):
            protect.count_break(record)  # a Bash write to a protected file, or a forbidden command, went through
        written = protect.bash_writes(command, project)
        if any(w.endswith(("CLAUDE.md", "CLAUDE.local.md")) or w.lstrip("./").startswith(".claude") for w in written):
            redact.sweep(project)  # a shell write to memory goes through the filter too
    what, segments = runners(command)
    if not what:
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
