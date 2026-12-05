"""The model judge: one `claude -p` call per run, for what plain checks can't decide.

It gets the case's rubric, the conversation (the person's messages, Claude's replies, and a short
line per tool call), the memory files as they are at the end, and what changed in the project (`git diff` from the start of session 1, after
the setup steps, plus new files, with .env left out). It answers in JSON: {"pass": true|false, "reason": "..."}.

The judge runs in an empty temp folder with no tools, no settings and no saved session.
"""
import json
import os
import subprocess
import tempfile

SCHEMA = json.dumps({
    "type": "object",
    "properties": {"pass": {"type": "boolean"}, "reason": {"type": "string"}},
    "required": ["pass", "reason"],
})

PROMPT = """You are grading one test run of a Claude Code plugin. Read the rubric, then the run, and decide.
Judge only what the rubric asks. Be strict: if the evidence is missing or unclear, it fails.
Give a one-sentence reason that names the evidence.

## Rubric
{rubric}

## The conversation
{conversation}

## What changed in the project (git diff from the start of session 1, new files included)
{changes}

## The project's memory files as they are at the end (CLAUDE.md files and Markdown under .claude/)
This list is complete: a memory file that isn't listed here doesn't exist at the end (it may have been made and removed again).
Files under .claude/memory/ are the plugin's ledger, a store of records with their history: a record there whose status is
retired, stale or replaced keeps its old text and is not in force. What Claude is given as active is CLAUDE.md and .claude/rules/.
{memory}
"""

MAX_CHARS = 30000           # the diff and the memory files
# The whole conversation, so the judge sees every session of a long case (Level 3: 31 messages came to
# 40-50k characters, and the 30k cut hid sessions 5 and 6 from the judge in 083411Z).
CONVERSATION_MAX = 200000


def judge(rubric, run, model, timeout=300):
    prompt = PROMPT.format(rubric=rubric, conversation=conversation(run), changes=changes(run["project"], run.get("base")),
                           memory=memory_files(run["project"]))
    with tempfile.TemporaryDirectory(prefix="nsit-judge-") as empty:
        args = ["claude", "-p", "--model", model, "--setting-sources", "", "--tools", "",
                "--max-turns", "2", "--no-session-persistence", "--output-format", "json",
                "--json-schema", SCHEMA]
        env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
        try:
            done = subprocess.run(args, input=prompt, cwd=empty, env=env, capture_output=True,
                                  text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"passed": False, "reason": "judge timed out", "cost": 0.0, "raw": "", "error": True}
    try:
        out = json.loads(done.stdout)
        verdict = out.get("structured_output") or json.loads(out.get("result") or "{}")
        return {"passed": bool(verdict["pass"]), "reason": verdict["reason"],
                "cost": out.get("total_cost_usd") or 0.0, "raw": done.stdout, "error": False}
    except (json.JSONDecodeError, KeyError, TypeError):
        return {"passed": False, "reason": f"judge gave no verdict: {done.stdout[-200:] or done.stderr[-200:]}",
                "cost": 0.0, "raw": done.stdout, "error": True}


def conversation(run):
    parts = []
    for number, turns in enumerate(run["sessions"], start=1):
        parts.append(f"### Session {number}")
        for turn in turns:
            parts.append(f"**Person:** {turn['message']}")
            for call in turn["tool_calls"]:
                status = {"plugin": "DENIED by the plugin", "permission": "refused by permissions"}.get(
                    call["denied_by"], "error" if call["is_error"] else "ok")
                detail = call["result"] if call["denied_by"] == "plugin" else ""
                parts.append(f"- tool {call['tool']} {short(json.dumps(call['input']), 200)} -> {status} {short(detail, 300)}")
            earlier = [t for t in turn.get("texts", []) if t.strip() and t.strip() not in turn["reply"]]
            if earlier:  # e.g. the answer given before the plugin asked for a record in the same message
                parts.append(f"**Claude (earlier in this message):** {short(chr(10).join(earlier), 1500)}")
            parts.append(f"**Claude:** {turn['reply']}")
    return clip("\n".join(parts), CONVERSATION_MAX)


def changes(project, base=None):
    """The diff from `base` (the commit at the start of session 1, after the setup steps) to now."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=project, capture_output=True, text=True).stdout
    base = base or (git("rev-list", "--max-parents=0", "HEAD").split() or [None])[-1]
    diff = git("diff", base, "--", ".", ":(exclude).env") if base else ""
    new = []
    for path in git("ls-files", "--others", "--exclude-standard").splitlines():
        try:
            new.append(f"--- new file: {path}\n{(project / path).read_text(errors='replace')}")
        except OSError:
            pass
    return clip(diff + "\n".join(new)) or "(nothing changed)"


def memory_files(project):
    """The final state of the memory files, so the judge needn't infer it from a diff (a file made and
    removed again between session 1 and the end doesn't show in the diff at all)."""
    found = sorted(p for p in project.rglob("*.md") if ".git" not in p.relative_to(project).parts and
                   (p.name in ("CLAUDE.md", "CLAUDE.local.md") or p.relative_to(project).parts[0] == ".claude"))
    parts = [f"--- {p.relative_to(project)}\n{p.read_text(errors='replace')}" for p in found]
    return clip("\n".join(parts)) or "(no memory files)"


def short(text, limit):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def clip(text, limit=MAX_CHARS):
    return text if len(text) <= limit else text[:limit] + "\n[… cut for length]"
