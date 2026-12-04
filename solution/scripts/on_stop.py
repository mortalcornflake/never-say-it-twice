"""Stop: when a memory may be due, ask Claude once to record it, then save what it gives.

It blocks the stop one time, with a reason holding the record's template and the who, when and
words the hooks already know. Claude answers with the record in a ```nsit-memory block in its
reply; on the next stop this hook reads the reply (last_assistant_message), redacts it and writes
the record into .claude/memory/ itself. Claude never needs a tool for it, so no permission prompt.
It lets the stop through when stop_hook_active is set (it already asked), when the reply already
held a record, or when nothing was spotted. Every stop also redacts the ledger and regenerates what
Claude reads from it.
"""
import json

import ledger
import redact
import serve

TEMPLATE = """never-say-it-twice: the person's last message may hold a decision, rule, fact or correction worth keeping.
If it does, reply with one short line saying what you kept, then the record in a fenced block exactly like this (fill in each field plainly; don't use a tool for it, the plugin saves the block):

```nsit-memory
topic: <two or three words, e.g. receipt dates>
kind: decision | fact | rule
why: <the reason, in one sentence>
source: {who}, {when}: "{words}"
applies: everywhere | <path globs it is limited to, e.g. src/api/**>
until: <what would end it, e.g. a PR merging; or none>
---
<the memory itself, in one or two plain sentences>
```

Write `applies` as path globs only if the person limited it to certain files or folders. Never copy a secret's value: name the variable or file instead.
If it replaces an older record in .claude/memory/, add `replaces: <that file's name>`. If it contradicts a line the person wrote in CLAUDE.md (outside the never-say-it-twice section), replace that line with the Edit tool and quote the old line in the source.
If nothing is worth keeping, just end your reply."""


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    pending = ledger.load_state(project, "pending.json")
    if pending and pending.get("session") not in (None, data.get("session_id")):
        pending = None  # left over from another session
    known = pending or {"who": ledger.who(project), "when": ledger.today(), "words": ""}
    secrets = redact.known_secrets(project)
    saved = [ledger.save_record(project, redact.redact(block, secrets), known)
             for block in ledger.blocks_in(data.get("last_assistant_message", ""))]
    if saved or not pending or data.get("stop_hook_active") or pending.get("asked"):
        ledger.clear_state(project, "pending.json")
        serve.regenerate(project)
        return
    pending["asked"] = True
    ledger.save_state(project, "pending.json", pending)
    words = pending["words"].replace('"', "'").replace("\n", " ")
    print(json.dumps({"decision": "block",
                      "reason": TEMPLATE.format(who=pending["who"], when=pending["when"], words=words)}))


if __name__ == "__main__":
    ledger.safely(main)
