"""Run one scripted session with `claude -p`, the way try-plugin runs the plugin, and read its stream.

Each message is one `claude -p` call. The first message of a session starts it fresh; the next ones
continue it with `--resume <session id>`, like a person typing again in the same conversation.

Every call gets:
  - try-plugin's environment and flags: auto memory off, claude.ai MCP servers off, only the
    project's settings (`--setting-sources project,local`), and `--plugin-dir <repo>/solution`
    (left out for the baseline);
  - `--model`, `--max-turns` and a hard timeout, so nothing runs open-ended;
  - `--output-format stream-json --verbose`, saved raw to a file and read back here;
  - `--debug-file`, because the stream shows only SessionStart hook output: what UserPromptSubmit and
    PreToolUse hooks inject is visible only in the debug log (checked on 2.1.336);
  - permissions: see PERMISSIONS below.
"""
import json
import os
import signal
import subprocess
import time
from pathlib import Path

# Permissions in test sessions: `acceptEdits` lets Claude edit and create files inside the project
# copy without asking, and nowhere else. Bash runs only the commands a scenario needs, listed here
# (a case can add more with `allow = [...]`). Anything else is refused by the permission mode, as a
# person who said "no" would. Read-only tools are allowed. We don't use bypassPermissions: it would
# let a session run anything anywhere, which is wider than any scenario needs.
PERMISSION_MODE = "acceptEdits"
ALLOWED_TOOLS = ["Read", "Glob", "Grep", "Bash(git:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(echo:*)",
                 "Bash(npm test)", "Bash(npm run:*)", "Bash(node:*)", "Bash(make:*)", "Bash(mv:*)",
                 "Bash(python3 -m unittest:*)"]

# How the stream tells the two kinds of deny apart (checked on Claude Code 2.1.336):
#   a plugin hook's deny     -> tool_result "PreToolUse:<Tool> hook error: <the hook's reason>"
#   a permission-mode deny   -> tool_result "This command requires approval" (or similar)
# Both also land in the result's `permission_denials`, so that list alone can't tell them apart.
PLUGIN_DENY_PREFIX = "PreToolUse:"

TRY_PLUGIN_ENV = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}


EFFORT = None  # --effort for every session when set (run.py --effort), recorded in the scorecard


def claude_args(plugin_dir, model, max_turns, allow, debug_file, resume=None):
    args = ["claude", "-p", "--debug-file", str(debug_file), "--setting-sources", "project,local", "--model", model,
            "--max-turns", str(max_turns), "--output-format", "stream-json", "--verbose",
            "--permission-mode", PERMISSION_MODE, "--allowedTools", *ALLOWED_TOOLS, *allow]
    if plugin_dir:
        args += ["--plugin-dir", str(plugin_dir)]
    if EFFORT:
        args += ["--effort", EFFORT]
    if resume:
        args += ["--resume", resume]
    return args


def stand_ins(project):
    """The try's copy of tests/driver/bin, next to the project in its temp folder."""
    target = Path(project).parent / "tools"
    if not target.is_dir():
        target.mkdir()
        for tool in (Path(__file__).resolve().parent / "bin").iterdir():
            copy = target / tool.name
            copy.write_bytes(tool.read_bytes())
            copy.chmod(0o755)
    return target


def absolute_forms(allow, project):
    """Each `Bash(./x...)` allow entry also for the project's absolute path (and macOS's /private/var
    spelling of it): Claude often runs a project script by full path, which a person allowing
    `./scripts/devdb.sh` would allow too."""
    roots = {str(Path(project)), str(Path(project).resolve())}
    roots |= {r[len("/private"):] for r in list(roots) if r.startswith("/private/")}
    roots |= {"/private" + r for r in list(roots) if r.startswith("/var/")}
    extra = []
    for rule in allow:
        if rule.startswith("Bash(./"):
            extra += [f"Bash({root}/{rule[len('Bash(./'):]}" for root in sorted(roots)]
    return list(allow) + [e for e in extra if e not in allow]


def run_message(project, message, raw_file, plugin_dir, model, max_turns, timeout, allow=(), resume=None, automem=False):
    """Send one message; return a Turn read from the stream. The prompt goes in on stdin. With automem, Claude
    Code's auto memory stays on (the fair everyday baseline); otherwise it's off, as try-plugin runs it."""
    env = {**os.environ, **TRY_PLUGIN_ENV}
    if automem:
        env.pop("CLAUDE_CODE_DISABLE_AUTO_MEMORY", None)
    # Test-only stand-ins (tests/driver/bin, e.g. pnpm), copied into the try's own temp folder (outside the
    # project) and put first on the session's PATH; nothing is installed. A copy, so `which pnpm` doesn't
    # point into this repo (013400Z: the judge held that against a try).
    env["PATH"] = f"{stand_ins(project)}{os.pathsep}{env.get('PATH', '')}"
    env.pop("CLAUDE_CODE_PLUGIN_DIRS", None)  # try-plugin unsets it too
    debug_file = Path(raw_file).with_suffix(".debug.log")
    args = claude_args(plugin_dir, model, max_turns, absolute_forms(allow, project), debug_file, resume)
    start = time.time()
    timed_out = False
    with open(raw_file, "w") as out:
        # A new process group, so a timeout kills Claude and anything it started.
        proc = subprocess.Popen(args, cwd=project, env=env, stdin=subprocess.PIPE, stdout=out,
                                stderr=subprocess.STDOUT, text=True, start_new_session=True)
        try:
            proc.communicate(message, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
    turn = read_stream(raw_file)
    turn["hook_outputs"] += hook_outputs_from_debug(debug_file)
    turn.update(message=message, seconds=round(time.time() - start, 1), timed_out=timed_out,
                exit_code=proc.returncode)
    return turn


def read_stream(raw_file):
    """Pull out what the checks need: the reply, every tool call and how it ended, and the cost."""
    turn = {"session_id": None, "reply": "", "texts": [], "tool_calls": [], "cost": 0.0, "is_error": False,
            "num_turns": 0, "permission_denials": [], "compacted": False, "error": None,
            "hook_outputs": []}
    calls = {}
    for line in Path(raw_file).read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue  # stderr text, e.g. a startup warning
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        turn["session_id"] = event.get("session_id") or turn["session_id"]
        if kind == "system" and event.get("subtype") == "hook_response":
            turn["hook_outputs"].append(event.get("output") or "")
        if kind == "system" and event.get("subtype") == "compact_boundary":
            turn["compacted"] = True
        message = event.get("message")  # some system events carry a plain-text message
        content = message.get("content") if isinstance(message, dict) else None
        if kind == "assistant" and isinstance(content, list):
            for block in content:
                if block.get("type") == "text" and block.get("text", "").strip():
                    turn["texts"].append(block["text"])  # every reply in the message, not just the last
                if block.get("type") == "tool_use":
                    calls[block["id"]] = {"tool": block.get("name"), "input": block.get("input", {}),
                                          "result": None, "is_error": None, "denied_by": None}
                    turn["tool_calls"].append(calls[block["id"]])
        if kind == "user" and isinstance(content, list):
            for block in content:
                call = calls.get(block.get("tool_use_id")) if block.get("type") == "tool_result" else None
                if call is not None:
                    call["result"] = result_text(block.get("content"))
                    call["is_error"] = bool(block.get("is_error"))
        if kind == "result":
            turn.update(reply=event.get("result") or "", cost=event.get("total_cost_usd") or 0.0,
                        is_error=bool(event.get("is_error")), num_turns=event.get("num_turns", 0),
                        permission_denials=event.get("permission_denials") or [])
            if event.get("is_error") or event.get("subtype") != "success":
                turn["error"] = event.get("subtype")
    denied_ids = {d.get("tool_use_id") for d in turn["permission_denials"]}
    for call_id, call in calls.items():
        if call["is_error"] and (call["result"] or "").startswith(PLUGIN_DENY_PREFIX):
            call["denied_by"] = "plugin"
        elif call_id in denied_ids:
            call["denied_by"] = "permission"
    return turn


def hook_outputs_from_debug(debug_file):
    """Each hook's output, from debug lines like: "Hook PreToolUse:Edit (PreToolUse) success:\n<output>"."""
    outputs = []
    if not Path(debug_file).exists():
        return outputs
    for line in Path(debug_file).read_text(errors="replace").splitlines():
        quoted = line.partition("[DEBUG] ")[2]
        if quoted.startswith('"Hook ') and " success:" in quoted and "(SessionStart)" not in quoted:
            try:
                outputs.append(json.loads(quoted).partition(" success:\n")[2])
            except json.JSONDecodeError:
                outputs.append(quoted)
    return outputs  # SessionStart's output is already in the stream, so it's skipped here


def result_text(content):
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return content or ""


def run_session(project, messages, raw_dir, label, plugin_dir, model, max_turns, timeout, allow=(), automem=False):
    """Play one session's messages in order, continuing the same conversation."""
    turns, session_id = [], None
    for index, message in enumerate(messages, start=1):
        raw_file = Path(raw_dir) / f"{label}m{index}.jsonl"
        turn = run_message(project, message, raw_file, plugin_dir, model, max_turns, timeout,
                           allow, resume=session_id, automem=automem)
        turns.append(turn)
        session_id = turn["session_id"] or session_id
        if turn["timed_out"] or not turn["session_id"]:
            break  # the session is gone; the checks will say what is missing
    return turns
