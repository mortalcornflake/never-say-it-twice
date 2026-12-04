"""Stop: when a memory may be due, ask Claude once to record it, then save what it gives.

Two things can make a memory due:
  - job 1: the person's message was spotted as a likely decision, rule or correction (on_prompt.py);
  - job 4: a command failed and another one worked for the same goal (after_bash.py).
It then blocks the stop one time, with a reason holding the record's format and the who, when and
evidence the hooks already know. Claude answers with the record in a ```nsit-memory block in its reply;
on the next stop this hook reads the reply (last_assistant_message), redacts it and writes the record
into .claude/memory/ itself. Claude never needs a tool for it, so there is no permission prompt.
It lets the stop through when stop_hook_active is set (it already asked), when the reply already held
a record, or when nothing is due. Every stop also regenerates what Claude reads from the ledger.
"""
import json

import ledger
import redact
import serve

FORMAT = """Reply with one short line saying what you kept, then the record in a fenced block exactly like this (fill in each field plainly; don't use a tool for it, the plugin saves the block):

```nsit-memory
topic: <two or three words, e.g. receipt dates>
kind: decision | fact | rule
why: <the reason, in one sentence>
source: {source}
applies: everywhere | <path globs it is limited to, e.g. src/api/**>
until: <what would end it, e.g. a PR merging; or none>
protects: <only for a rule that forbids editing certain files: their paths or globs; otherwise leave this line out>
---
<the memory itself, in one or two plain sentences>
```

Write `applies` as path globs only if it's limited to certain files or folders. Never copy a secret's value: name the variable or file instead. Don't also write it into CLAUDE.md: the plugin serves the record there.
If nothing is worth keeping, just end your reply."""

MEMORY = """never-say-it-twice: the person's last message may hold a decision, rule, fact or correction worth keeping.
If it corrects or updates one of the active records listed below, add `replaces: <its id>` and write the whole updated memory, keeping what still holds (for example the full command, with the new value).
If it contradicts a line the person wrote in CLAUDE.md (outside the never-say-it-twice section), replace that line with the Edit tool, and in the source quote the old line and say it came from CLAUDE.md."""

LEARN = """never-say-it-twice: a command failed and another one worked for the same goal ({goal}):
- failed: `{failed}`: "{reason}"
- worked: `{worked}`
If that's a lasting fact about how this project works, keep it as a record with kind: fact, why: why the failing command doesn't work here, and the fact itself (e.g. "Run the {goal} with `{worked}`, not `{failed}`")."""

MAX_LISTED = 15


def learned(project, session):
    """(goal, failed call, working call) if a call failed and a later one worked for the same goal."""
    state = ledger.load_state(project, "bash.json") or {}
    if state.get("session") != session or state.get("asked"):
        return None
    calls = state.get("calls", [])
    for i, bad in enumerate(calls):
        if bad["failed"]:
            good = next((c for c in calls[i:] if c["goal"] == bad["goal"] and not c["failed"]
                         and c["command"] != bad["command"]), None)
            if good:
                return bad["goal"], bad, good
    return None


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    session = data.get("session_id")
    pending = ledger.load_state(project, "pending.json")
    if pending and pending.get("session") not in (None, session):
        pending = None  # left over from another session
    known = pending or {"who": ledger.who(project), "when": ledger.today(), "words": ""}
    secrets = redact.known_secrets(project)
    saved = [ledger.save_record(project, redact.redact(block, secrets), known)
             for block in ledger.blocks_in(data.get("last_assistant_message", ""))]
    if saved or data.get("stop_hook_active"):
        finish(project)
        return

    asks, source = [], None
    if pending and not pending.get("asked"):
        pending["asked"] = True
        ledger.save_state(project, "pending.json", pending)
        words = pending["words"].replace('"', "'").replace("\n", " ")
        asks.append(MEMORY)
        source = f'{pending["who"]}, {pending["when"]}: "{words}"'
    lesson = learned(project, session)
    if lesson:
        goal, bad, good = lesson
        state = ledger.load_state(project, "bash.json")
        state["asked"] = True
        ledger.save_state(project, "bash.json", state)
        reason = bad["reason"].replace('"', "'")
        asks.append(LEARN.format(goal=goal, failed=bad["command"], reason=reason, worked=good["command"]))
        source = source or f'{known["who"]}, {known["when"]}: `{bad["command"]}` failed: "{reason}"'
    if not asks:
        finish(project)
        return
    if len(asks) == 2:
        source += " (for the command fact: the failed command and its error)"
    reason = "\n\n".join(asks) + "\n\n" + FORMAT.format(source=source) + active_list(project)
    print(json.dumps({"decision": "block", "reason": reason}))


def finish(project):
    ledger.clear_state(project, "pending.json")
    ledger.clear_state(project, "overrule.json")
    serve.regenerate(project)


def active_list(project):
    """The active records, one short line each (capped), so Claude can say which one is replaced."""
    active = [r for r in ledger.records(project) if ledger.is_active(r)][-MAX_LISTED:]
    if not active:
        return ""
    return "\n\nActive records:\n" + "\n".join(f"- {r['id']}: {serve.line_for(r)[2:][:150]}" for r in active)


if __name__ == "__main__":
    ledger.safely(main)
