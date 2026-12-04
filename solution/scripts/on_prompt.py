"""UserPromptSubmit: spot a likely decision, rule or correction with a cheap check in plain code.

When it fires, it adds a short note and remembers (redacted) what was said, so the Stop hook can ask
for a record when the reply ends. Every check is logged, fired or not, without the message's text,
so the word lists can be tuned later. It also brings back scoped records whose paths the message
names, since a rules file loads only once Claude reads or edits a matching file.
"""
import fnmatch
import json
import re
import time

import ledger
import protect
import redact

# A memory is likely when a cue word appears with a reason, or a strong cue appears on its own.
CUES = r"\b(decision|decided|agreed|let's|let us|always|never|rule|correction|remember|from now on|" \
       r"don't|do not|leave\b.*\balone|until|(keep|bear) (\w+ )?in mind|note (for later|that)|for future reference|" \
       r"instead of|we use|prefer|the command (is|for)|is done with)\b"
STRONG = r"\b(decision|decided|agreed|rule|correction|remember|from now on|(keep|bear) (\w+ )?in mind|" \
         r"note for later|for future reference)\b"
REASON = r"\bbecause\b|\bsince\b|\bso that\b|\bas\b .{3,40}\b(needs?|parses?|reads?|breaks?)\b|:\s|\s[-–—]\s"
MAX_WORDS = 400


def spot(prompt):
    """(fired, cue words found, has a reason)."""
    lowered = prompt.lower()
    cues = sorted({m.group(0) for m in re.finditer(CUES, lowered)})
    strong = bool(re.search(STRONG, lowered))
    reason = bool(re.search(REASON, lowered))
    return bool(cues) and (reason or strong), cues, reason


def scoped_reminders(project, prompt):
    """Lines for active scoped records whose globs match a path named in the message."""
    words = [w.strip("`'\".,;:()") for w in prompt.split() if "/" in w]
    lines = []
    for record in ledger.records(project):
        globs = ledger.scope(record)
        if ledger.is_active(record) and globs and any(
                fnmatch.fnmatch(w, g) or w.startswith(g.split("*")[0].rstrip("/")) for w in words for g in globs):
            lines.append(record["body"].splitlines()[0] if record["body"] else record["meta"].get("why", ""))
    return lines


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    prompt = data.get("prompt", "")
    fired, cues, reason = spot(prompt)
    ledger.log(project, "spot.jsonl", {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "fired": fired,
                                       "cues": cues, "reason": reason, "length": len(prompt)})
    if protect.OVERRULE.search(prompt):  # the person overrules a rule for this message, in a word
        ledger.save_state(project, "overrule.json", {"session": data.get("session_id")})
    else:
        ledger.clear_state(project, "overrule.json")
    notes = []
    if fired:
        words = redact.redact(prompt, redact.known_secrets(project))[:MAX_WORDS]
        ledger.save_state(project, "pending.json", {
            "session": data.get("session_id"), "since": time.time(), "asked": False,
            "who": ledger.who(project), "when": ledger.today(), "words": words})
        notes.append("never-say-it-twice: this message may hold a decision, rule or correction worth "
                     "keeping. When your reply ends you'll be asked whether to record it.")
    reminders = scoped_reminders(project, prompt)
    if reminders:
        notes.append("Kept memory for the paths named here:\n" + "\n".join(f"- {r}" for r in reminders))
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": "\n\n".join(notes)}}))


if __name__ == "__main__":
    ledger.safely(main)
