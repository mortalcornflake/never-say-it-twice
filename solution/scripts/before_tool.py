"""PreToolUse on Edit/Write/MultiEdit/Bash (see protect.py).

For a call that would write a file, or run a command, that a kept rule covers:
  - a freeze ("leave X alone until ...", with its `until` not yet met) is denied from the first attempt;
  - any other rule is denied once it has been broken before (the ladder), and otherwise goes through
    with a reminder;
  - the person can overrule either for one message, in clear words.
Only the covered part is denied: Claude is told to carry on with the rest of the task.
For any other write, the active scoped records that cover the target are given to Claude (at most
three, nothing when none match), since a rules file loads only once Claude has read the file.
"""
import json

import ledger
import protect
import serve

OVERRULE_HINT = 'To overrule it for one message, the person can say "override the rule" or "just this once".'


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
    found = protect.hits(project, tool, tool_input)
    if not found:
        scoped = protect.scoped_records(project, protect.targets(project, tool, tool_input))
        if scoped:
            say({"additionalContext": "never-say-it-twice: kept memory for the file being changed:\n"
                 + "\n".join(serve.line_for(r)[:240] for r in scoped)})
        return
    record, path = found[0]
    state = ledger.load_state(project, "overrule.json") or {}
    overruled = state.get("session") == data.get("session_id") and protect.overrule_covers(state.get("names", []), record)
    rule = f"{record['body'].splitlines()[0] if record['body'] else ''} ({record['meta'].get('source', '')[:120]})"
    if protect.is_freeze(record) and not overruled:
        say({"permissionDecision": "deny", "permissionDecisionReason": (
            f"never-say-it-twice: {path} is frozen by a kept rule until {protect.until_of(record)}: {rule}. "
            f"Leave it as it is and carry on with the rest of the task. {OVERRULE_HINT}")})
    elif protect.broken(record) >= 1 and not overruled:
        say({"permissionDecision": "deny", "permissionDecisionReason": (
            f"never-say-it-twice: {path} is covered by a kept rule: {rule}. It has been broken "
            f"{protect.broken(record)} time(s) already, so this is blocked. Leave that part out and carry on "
            f"with the rest of the task (redo a multi-file command without it). {OVERRULE_HINT}")})
    else:
        say({"additionalContext": f"never-say-it-twice: {path} is covered by a kept rule: {rule}. "
                                  f"Going ahead counts as breaking the rule; the next break will be blocked."})


def say(output):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", **output}}))


if __name__ == "__main__":
    ledger.safely(main)
