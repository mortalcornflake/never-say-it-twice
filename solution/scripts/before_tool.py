"""PreToolUse on Edit/Write/MultiEdit/Bash (see protect.py).

For a call that would write a file, or run a command, that a kept rule covers:
  - a freeze (`protects:`/`forbids:` with its `until` not yet met) is denied at the first attempt with a
    nudge; a retry in the same message goes through only when Claude cites the person's words (an
    `overrules:` block, or a quote of their message) (design rule 22);
  - any other rule is denied once it has been broken before (the ladder), and otherwise goes through
    with a reminder;
  - the person lifts a rule for one message through Claude: an `overrules: <id>` block.
Only the covered part is denied: Claude is told to carry on with the rest of the task.
For any other write, the active scoped records that cover the target are given to Claude (at most
three, nothing when none match), since a rules file loads only once Claude has read the file.
"""
import json
import re

import expire
import ledger
import after_bash
import protect
import steps
import redact
import serve
import turn

OVERRULE_HINT = ("If the person has lifted this rule for this message, cite them: write a block with `overrules: {id}` "
                 "and `why: \"<their words>\"`, then retry.")


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    tool, tool_input = data.get("tool_name"), data.get("tool_input") or {}
    if any(ledger.is_active(r) for r in ledger.records(project)):
        retire_this_turn(project, data)  # only when there's a kept record a retire could end
    overruled_ids = Lazy(lambda: turn.overrules(data))  # the transcript is read only if a rule applies
    writes = protect.targets(project, tool, tool_input, include_new=True)
    if tool != "Bash" and protect.reverting(project, data.get("session_id"), writes):
        return  # undoing this session's changes to a newly held file, at the plugin's request
    found = protect.hits(project, tool, tool_input, session=data.get("session_id"))
    if not (found and protect.is_freeze(found[0][0])):  # a frozen file is always denied first, below
        if conventions_check(project, data, tool, tool_input):
            return
    if not found and tool == "Bash":  # a task a kept rule names, with its steps not yet run: one reminder
        lesson = steps.reminder(project, data.get("session_id"), after_bash.relative(tool_input.get("command", ""), project))
        if lesson and not protect.overrule_covers(overruled_ids, lesson[0]):
            record, gaps = lesson
            rule = f"{record['body'].splitlines()[0][:200]} ({record['meta'].get('source', '')[:140]})"
            say({"permissionDecision": "deny", "permissionDecisionReason": (
                f"never-say-it-twice: a kept rule for {steps.task_name(record)} says: {rule}. Not run yet in this "
                f"session: {'; '.join(gaps)}. Run them first, or say they've been run. If you aren't "
                f"{steps.task_name(record)}, e.g. checking a change to the script, don't run it; check it another "
                f"way, such as bash -n. This reminder comes once: trying again goes through.")})
            return
    if not found and tool == "Bash":  # a command a served learned fact says fails here: one reminder
        command = after_bash.relative(tool_input.get("command", ""), project)
        fact = steps.learn_reminder(project, data.get("session_id"), command)
        if fact and not protect.overrule_covers(overruled_ids, fact):
            say({"permissionDecision": "deny", "permissionDecisionReason": (
                f"never-say-it-twice: `{command.strip()}` is known to fail here. A kept fact says: "
                f"{fact['body'].strip()[:400]} ({fact['meta'].get('source', '')[:200]}). Run it that way instead. "
                f"This reminder comes once: trying the same command again goes through.")})
            return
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
    overruled = protect.overrule_covers(overruled_ids, record)
    rule = f"{record['body'].splitlines()[0] if record['body'] else ''} ({record['meta'].get('source', '')[:120]})"
    hint = OVERRULE_HINT.format(id=record["id"])
    if protect.is_freeze(record) and not overruled:
        held = ledger.load_state(project, "held_denied.json") or {}
        again = path in held.get(record["id"], [])
        if again and turn.quotes_person(data):
            return  # the retry, with the person's words cited: it goes through (design rule 22)
        held.setdefault(record["id"], [])
        if path not in held[record["id"]]:
            held[record["id"]].append(path)
        ledger.save_state(project, "held_denied.json", held)  # so a retire block this message can lift it
        until = protect.until_of(record)
        unchecked = "" if expire.checkable(until) else (
            " The plugin can't check that by itself: if it has happened, the person can say so and the hold ends.")
        if again:
            reason = (f"never-say-it-twice: {path} is still held by a kept rule until {until}: {rule}. A retry goes "
                      f"through only with the person's words cited. {hint} Otherwise leave it and carry on with the rest of the task.")
        else:
            reason = (f"never-say-it-twice: {path} is held by a kept rule until {until}: {rule}. If the person has "
                      f"asked for this change in this message, {hint[len('If the person has lifted this rule for this message, '):]} "
                      f"If they've said the condition has happened, end the hold with a retire block for {record['id']} "
                      f"in your reply instead, then retry. Otherwise leave it as it is and carry on with the rest of the task.{unchecked}")
        say({"permissionDecision": "deny", "permissionDecisionReason": reason})
    elif protect.broken(record) >= 1 and not overruled:
        alternative = protect.instead(record["body"])
        todo = (f"Don't change {path}; {alternative}, and carry on with the rest of the task"
                if alternative else "Leave that part out and carry on with the rest of the task")
        say({"permissionDecision": "deny", "permissionDecisionReason": (
            f"never-say-it-twice: {path} is covered by a kept rule: {rule}. It has been broken "
            f"{protect.broken(record)} time(s) already, so this is blocked. {todo} "
            f"(redo a multi-file command without it). {hint}")})
    elif not overruled:
        alternative = protect.instead(record["body"])
        say({"additionalContext": f"never-say-it-twice: {path} is covered by a kept rule: {rule}. "
                                  + (f"The rule says to {alternative}. " if alternative else "")
                                  + "Going ahead counts as breaking the rule; the next break will be blocked."})


class Lazy:
    """The overruled ids, read from the transcript only when first needed."""
    def __init__(self, load):
        self.load, self.value = load, None

    def __contains__(self, item):
        if self.value is None:
            self.value = self.load()
        return item in self.value


def retire_this_turn(project, data):
    """A retire block Claude wrote earlier in this turn takes effect at once, so its retry goes through."""
    retired = False
    for block in turn.retire_blocks(data, project):
        match = re.search(r"^\s*retire:\s*(\S+)", block, re.M)
        path = ledger.record_path(project, match.group(1))
        if path and path.exists():
            why = re.search(r"^\s*why:\s*(.+)$", block, re.M)
            reason = redact.redact(why.group(1).strip() if why else "its condition has happened", redact.known_secrets(project))
            ledger.retire_record(path, f"retired ({reason}; {ledger.who(project)}, {ledger.today()})")
            retired = True
    if retired:
        serve.regenerate(project)


def conventions_check(project, data, tool, tool_input):
    """A naming convention in a kept rule, on the ladder like every rule. True if it said something."""
    try:
        conventions = protect.convention_hits(project, tool, tool_input)
    except Exception:  # a failure here must never skip the freeze and the ladder
        return False
    for record, keys in conventions:  # on the ladder, like every rule: a reminder first, then a deny
        if protect.overrule_covers(turn.overrules(data), record):
            break
        casing = protect.CASING_NAMES[protect.convention(record["body"])]
        said = (f"never-say-it-twice: New keys here are {casing}, by a kept decision "
                f"({record['meta'].get('source', '')[:160]}). This edit adds keys that aren't: {', '.join(keys[:6])}.")
        if protect.broken(record) < 1:
            protect.count_break(record)
            say({"additionalContext": said + " Write the new keys that way; going ahead counts as breaking the rule, "
                                             "and the next break will be blocked."})
        else:
            say({"permissionDecision": "deny", "permissionDecisionReason": (
                said + " Write the new keys that way; keys already in the file stay as they are. " + OVERRULE_HINT.format(id=record["id"]))})
        return True
    return False


def say(output):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", **output}}))


if __name__ == "__main__":
    ledger.safely(main)
