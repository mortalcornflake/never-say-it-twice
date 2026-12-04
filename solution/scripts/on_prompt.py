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

import contradict
import ledger
import protect
import redact

# A memory is likely on a clear request to keep something, or on a cue word that comes with a reason.
# A colon or a dash alone is not a reason, and "remember", "rule" or "decision" alone is not a request.
KEEP = r"\b(remember (this|that)|please remember|(keep|bear) (\w+ )?in mind|note for later|for future reference|" \
       r"from now on|going forward|correction)\b|^\s*(rule|decision|note|correction)\s*:|\bleave\b.*\balone until\b"
CUES = r"\b(decision|decided|agreed|let's|let us|always|never|rule|remember|don't|do not|leave\b.*\balone|until|" \
       r"instead of|we use|prefer|the command (is|for)|is done with)\b"
REASON = r"\b(because|since|so that|otherwise|or else|which means|it's generated|they're generated|is generated)\b|" \
         r"\bas\b .{3,40}\b(needs?|parses?|reads?|breaks?)\b"
MAX_WORDS = 400


def spot(prompt):
    """(fired, cue words found, has a reason)."""
    lowered = prompt.lower()
    cues = sorted({m.group(0) for m in re.finditer(CUES, lowered)})
    keep = bool(re.search(KEEP, lowered, re.M))
    reason = bool(re.search(REASON, lowered))
    return keep or (bool(cues) and reason), cues, reason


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


def exact_replacement(own, prompt, secrets):
    """The person's line with the correction applied, for Claude to put in with Edit; None if it isn't
    clear-cut, or if the line holds a secret (the plugin never writes a secret, or [secret], into it)."""
    if not own:
        return None
    new = contradict.replacement(own[1].strip(), prompt)
    return new if new and redact.redact(own[1], secrets) == own[1] else None


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    prompt = data.get("prompt", "")
    fired, cues, reason = spot(prompt)
    ledger.log(project, "spot.jsonl", {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "fired": fired,
                                       "cues": cues, "reason": reason, "length": len(prompt)})
    names = protect.overrule(prompt)  # the person overrules a rule (or all) for this message, in clear words
    if names is not None:
        ledger.save_state(project, "overrule.json", {"session": data.get("session_id"), "names": names})
    else:
        ledger.clear_state(project, "overrule.json")
    notes = []
    if fired:
        secrets = redact.known_secrets(project)
        words = redact.redact(prompt, secrets)[:MAX_WORDS]
        # The person's CLAUDE.md line a correction contradicts is found now, before Claude may edit it,
        # so the record can name it either way (see on_stop.py).
        own = contradict.contradicted_line(protect.person_lines(project), prompt)
        ledger.save_state(project, "pending.json", {
            "session": data.get("session_id"), "since": time.time(), "asked": False,
            "who": ledger.who(project), "when": ledger.today(), "words": words,
            "own_line": [own[0], redact.redact(own[1], secrets)] if own else None,  # redacted before it's stored
            "own_hash": contradict.line_hash(own[1]) if own else None,
            "own_new": exact_replacement(own, prompt, secrets)})
        notes.append("never-say-it-twice: this message may hold a decision, rule or correction worth "
                     "keeping. When your reply ends, the plugin (not the person) will ask you to record it; "
                     "there's no need to ask the person for permission or mention it to them.")
    reminders = scoped_reminders(project, prompt)
    if reminders:
        notes.append("Kept memory for the paths named here:\n" + "\n".join(f"- {r}" for r in reminders))
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": "\n\n".join(notes)}}))


if __name__ == "__main__":
    ledger.safely(main)
