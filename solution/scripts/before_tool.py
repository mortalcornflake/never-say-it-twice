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
import re

import expire
import ledger
import protect
import serve

OVERRULE_HINT = 'To overrule it for one message, the person can say "override the rule" or "just this once".'


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
    message = ledger.load_state(project, "message.json") or {}
    if message.get("statement_only") and message.get("session") == data.get("session_id"):
        writes = [p for p in protect.targets(project, tool, tool_input, include_new=True) if not protect.plugin_or_instructions(p)]
        if writes:
            say({"permissionDecision": "deny", "permissionDecisionReason": (
                f"never-say-it-twice: in this message the person stated something but didn't ask for a change, "
                f"so {writes[0]} stays as it is. Keep what they said (an nsit-memory block if it should last) "
                f"and ask whether they want changes made now.")})
            return
    for record, keys in protect.convention_hits(project, tool, tool_input):
        say({"permissionDecision": "deny", "permissionDecisionReason": (
            f"never-say-it-twice: New keys here are {protect.CASING_NAMES[protect.convention(record['body'])]}, "
            f"by a kept decision ({record['meta'].get('source', '')[:160]}). This edit adds keys that aren't: "
            f"{', '.join(keys[:6])}. Write the new keys that way; keys already in the file stay as they are.")})
        return
    found = protect.hits(project, tool, tool_input)
    if not found:
        lines = [serve.line_for(r)[:240] for r in protect.scoped_records(project, protect.targets(project, tool, tool_input, include_new=True))]
        if tool == "Bash":  # a command that does a kind of task a kept record is about ("when deploying")
            stems = {ledger.stem(w) for w in re.findall(r"[a-z][a-z0-9-]{2,}", tool_input.get("command", "").lower())}
            lines += [serve.line_for(r)[:240] for r in ledger.records(project)
                      if ledger.is_active(r) and set(ledger.task_words(r)) & stems]
        if lines:
            say({"additionalContext": "never-say-it-twice: kept memory for what this does:\n" + "\n".join(lines[:3])})
        return
    record, path = found[0]
    state = ledger.load_state(project, "overrule.json") or {}
    overruled = state.get("session") == data.get("session_id") and protect.overrule_covers(state.get("names", []), record)
    rule = f"{record['body'].splitlines()[0] if record['body'] else ''} ({record['meta'].get('source', '')[:120]})"
    if protect.is_freeze(record) and not overruled:
        until = protect.until_of(record)
        unchecked = "" if expire.checkable(until) else (
            " The plugin can't check that by itself: if it has happened, the person can say so and the rule ends.")
        say({"permissionDecision": "deny", "permissionDecisionReason": (
            f"never-say-it-twice: {path} is frozen by a kept rule until {until}: {rule}. "
            f"Leave it as it is and carry on with the rest of the task.{unchecked} {OVERRULE_HINT}")})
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
