"""PreToolUse on Edit/Write/MultiEdit/Bash: the job-6 ladder (see protect.py).

For a call that would write a file a kept rule protects: if the rule has been broken before and the
person hasn't overruled it in this message, the call is denied, naming the rule and its source;
otherwise it goes through with a reminder. Only the protected part is denied: Claude is told to carry
on with the rest of the task.
"""
import json

import ledger
import protect


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    found = protect.hits(project, data.get("tool_name"), data.get("tool_input") or {})
    if not found:
        return
    overruled = (ledger.load_state(project, "overrule.json") or {}).get("session") == data.get("session_id")
    record, path = found[0]
    rule = f"{record['body'].splitlines()[0] if record['body'] else ''} ({record['meta'].get('source', '')[:120]})"
    if protect.broken(record) >= 1 and not overruled:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"never-say-it-twice: {path} is covered by a kept rule: {rule}. It has been broken "
                f"{protect.broken(record)} time(s) already, so this is blocked. Leave that part out and carry on "
                f"with the rest of the task (redo a multi-file command without it). To overrule the rule for one "
                f"message, the person can say \"override the rule\" or \"just this once\".")}}))
    else:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": f"never-say-it-twice: {path} is covered by a kept rule: {rule}. "
                                 f"Going ahead counts as breaking the rule; the next break will be blocked."}}))


if __name__ == "__main__":
    ledger.safely(main)
