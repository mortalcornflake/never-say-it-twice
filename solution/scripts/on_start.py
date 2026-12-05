"""SessionStart: retire expired records and flag stale ones (expire.py), redact the ledger, and
regenerate what Claude reads from it. Every session (and after compaction) it gives Claude the standing
instruction: write an nsit-memory block when the person states something worth keeping. The model is
the primary spotter; on_prompt's cheap check backs it up.

When records stop applying, it says so in this session: Claude Code loads CLAUDE.md before this hook
runs, so the copy Claude has may still show them. After compaction (source "compact"), it also injects a capped digest of the active records: the
CLAUDE.md section is loaded again by Claude Code, but a scoped rule otherwise survives only as a
paraphrase in the summary.
"""
import json

import contradict
import expire
import ledger
import serve


STANDING = """never-say-it-twice keeps this project's memory. The person is {who}; today is {date}.
When the person states a decision, rule, fact or correction that should still hold in later sessions (whether or not they say why), end that reply with one fenced block per memory:
```nsit-memory
topic: <two or three words>
kind: decision | fact | rule
why: <the reason, if given or clear>
source: {who}, {date}: "<their words>"
applies: everywhere | <path globs> | <a task, e.g. when deploying>
until: <what ends it, or none>
---
<the memory, in one or two plain sentences>
```
Keep their conditions and timing ("not yet", "from next week"). Keeping a memory is not a request to act on it: don't change code for it unless asked. Fields you add when they apply, since the plugin acts only on what you state: `protects:` files (or `file::function`) it forbids editing, with `until:` when it ends; `forbids:` a command it forbids running, as written; `steps:` the commands a task rule says to run first; `replaces:` the record id or `CLAUDE.md line N` it corrects; `narrows:` the person's CLAUDE.md line it makes an exception to, exactly. If the person lifts a kept rule for this message, write a block with only `overrules: <id>` and `why: "<their words>"` before retrying. """ + ledger.ONE_PER_BLOCK + """ """ + ledger.NO_CLAUDE_MD + """ Never copy a secret's value. Don't write one for questions, one-off task details, small talk or thanks. To end a kept rule whose condition has happened, write a block with only `retire: <record id>` and `why: <what happened>`."""


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    if not project.is_dir():
        return
    changed = expire.check(project)
    for record_id, status in changed:
        ledger.log(project, "expire.jsonl", {"time": ledger.today(), "record": record_id, "status": status})
    records = serve.regenerate(project)
    who = ledger.who(project)
    notes = [STANDING.format(who=who, date=ledger.today())]
    own_rules = claude_md_rules_note(project)
    if own_rules:
        notes.append(own_rules)
    conditions = serve.open_conditions(records)
    if conditions:
        notes.append("Kept rules waiting on something the plugin can't check by itself:\n" + conditions)
    if changed:
        # Claude Code has already loaded CLAUDE.md by the time this hook runs, so say so in this session.
        by_id = {r["id"]: r for r in records}
        lines = [f"- {serve.line_for(by_id[i])[2:][:160]} -> {status}" for i, status in changed if i in by_id]
        notes.append("never-say-it-twice: these kept memories stopped applying at the start of this session. "
                     "They are no longer in force, even if the CLAUDE.md loaded for this session still shows them:\n"
                     + "\n".join(lines[:10]))
    seen = ledger.load_state(project, "stale_lines_seen.json") or {}
    stale = [(n, line, gone) for n, line, gone in expire.stale_person_lines(project)
             if contradict.line_hash(line) not in seen]  # each stale line is pointed out once
    if stale:
        seen.update({contradict.line_hash(line): ledger.today() for _, line, _ in stale})
        ledger.save_state(project, "stale_lines_seen.json", seen)
        notes.append("never-say-it-twice: lines in the person's own CLAUDE.md name things that no longer exist. "
                     "The plugin hasn't changed them (the lines are the person's): mention it, and suggest the fix.\n"
                     + "\n".join(f'- CLAUDE.md line {n}: "{line[:120]}": {gone}' for n, line, gone in stale[:5]))
    if data.get("source") == "compact":
        digest = serve.compact_digest(records)
        if digest:
            notes.append("never-say-it-twice: kept memory for this project, after compaction:\n" + digest)
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": "\n\n".join(notes)}}))


CLAUDE_MD_RULES = ("never-say-it-twice, once for this project: if a line the person wrote in CLAUDE.md forbids editing "
                   "files or running commands, end your first reply with one block per such line (kind: rule, "
                   "source: CLAUDE.md line N: \"<the line>\", protects: or forbids:, until: if it says), so the plugin can "
                   "hold it. If none does, write nothing.")


def claude_md_rules_note(project):
    """Once per project, and again whenever the person's lines change (design rule 21): ask Claude to
    record the person's own CLAUDE.md rules with protects/forbids. It rides on the first reply."""
    lines = ledger.person_lines(project)
    if not lines:
        return None
    digest = contradict.line_hash("\n".join(t for _, t in lines))
    if (ledger.load_state(project, "claude_md_rules.json") or {}).get("hash") == digest:
        return None
    ledger.save_state(project, "claude_md_rules.json", {"hash": digest, "when": ledger.today()})
    return CLAUDE_MD_RULES


if __name__ == "__main__":
    ledger.safely(main)
