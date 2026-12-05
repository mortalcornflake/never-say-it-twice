"""UserPromptSubmit: spot a likely decision, rule or correction with a cheap check in plain code.

When it fires, it adds a short note and remembers (redacted) what was said, so the Stop hook can ask
for a record when the reply ends. Every check is logged, fired or not, without the message's text,
so the word lists can be tuned later. It also brings back scoped records whose paths the message
names, since a rules file loads only once Claude reads or edits a matching file.
"""
import fnmatch
import json
import re
from pathlib import Path
import time

import contradict
import ledger
import protect
import redact
import serve

# A memory is likely on a clear request to keep something, or on a cue word that comes with a reason.
# A colon or a dash alone is not a reason, and "remember", "rule" or "decision" alone is not a request.
KEEP = r"\b(remember (this|that)|please remember|(keep|bear) (\w+ )?in mind|note for later|for future reference|" \
       r"from now on|going forward|correction)\b|^\s*(rule|decision|note|correction)\s*:|\bleave\b.*\balone until\b"
CUES = r"\b(decision|decided|agreed|let's|let us|always|never|whenever|rule|remember|don't|do not|has to|have to|" \
       r"must|leave\b.*\balone|until|instead of|we use|we're on|prefer|the command (is|for)|is done with)\b"
# A reason: said outright, or as an explanation in the next sentence ("The mobile app expects it.").
REASON = r"\b(because|since|so that|otherwise|or else|which means|that's why|that is why|it's generated|" \
         r"they're generated|is generated|expects?|relies on|rely on|makes|breaks?|they read|it reads)\b|" \
         r"\bas\b .{3,40}\b(needs?|parses?|reads?|breaks?)\b"
# A condition or timing added to something just agreed: "Don't change anything yet, I'll sort the rollout next week."
CONDITION = r"\b(not yet|yet|for now|next week|next month|later|until|rollout|for the moment|" \
            r"temporar\w*|only once|once the)\b"
NEGATION = r"\b(not|isn't|isnt|aren't|wasn't|hasn't|haven't|won't|no|never|yet)\b"
MAX_WORDS = 400


def spot(prompt):
    """(fired, cue words found, has a reason)."""
    lowered = prompt.lower()
    cues = sorted({m.group(0) for m in re.finditer(CUES, lowered)})
    keep = bool(re.search(KEEP, lowered, re.M))
    reason = bool(re.search(REASON, lowered))
    return keep or (bool(cues) and reason), cues, reason


def scoped_reminders(project, prompt):
    """Served lines for active records the message touches: a path named in it matching their scope, or a
    file named by itself ("serializers.py") that they scope or hold. The served line carries what goes with
    a hold, e.g. "(adding new code beside the existing code is fine)", so Claude knows before it decides."""
    tokens = [w.strip("`'\".,;:()?!") for w in prompt.split()]
    paths = [w for w in tokens if "/" in w]
    names = {w for w in tokens if re.fullmatch(r"[\w.-]+\.\w{1,6}", w)}
    lines = []
    for record in ledger.records(project):
        if not ledger.is_active(record):
            continue
        globs = ledger.scope(record)
        files = [g for g in globs + protect.held_files(record) if "*" not in g]
        named = any(fnmatch.fnmatch(w, g) or w.startswith(g.split("*")[0].rstrip("/")) for w in paths for g in globs) \
            or any(Path(f).name in names for f in files)
        if named:
            lines.append(serve.line_for(record)[2:])
    return lines


WHO_WORDS = {"user", "users", "person", "people", "they", "them", "their", "someone", "somebody", "anyone", "he", "she",
             "him", "her", "us", "owner", "says", "say", "said", "tells", "tell", "told", "confirms", "confirm",
             "confirmed", "lets", "let", "know", "knows", "announces", "announced"}


def condition_words(project, record, until):
    """The stems of what a condition is about ("sandbox", "account", "approv"), leaving out who says it:
    who-words in general, the person's name (from the record's source and git), and any name just
    before says/tells/confirms."""
    names = {w.lower() for w in ledger.who(project).split()}
    names |= {w.lower() for w in re.findall(r"[A-Za-z]+", record["meta"].get("source", "").split(",")[0])}
    names |= {m.lower() for m in re.findall(r"\b([A-Z][a-z]+)\s+(?:says|said|tells|told|confirms|confirmed|lets)\b", until)}
    return [ledger.stem(w) for w in ledger.content_words(until) if w not in WHO_WORDS | names]


COMPLETION = re.compile(r"\b(merged|merge[sd]?|approved|done|finished|complete[d]?|shipped|landed|released|live|"
                        r"sorted|ready|over|happened|closed|resolved|fixed|signed|deployed|published|out)\b", re.I)
ASKING = re.compile(r"^\s*(?:what|whats|what's|is|are|was|were|has|have|did|does|do|can|could|would|will|should|"
                    r"when|where|why|how|which|who)\b|\b(?:whether|if)\b", re.I)


def statements(prompt):
    """The sentences that state something: not questions, not under a negation (or "yet")."""
    for sentence in re.split(r"(?<=[.!?\n])\s+", prompt):
        sentence = sentence.strip()
        if not sentence or sentence.endswith("?") or ASKING.search(sentence) or re.search(NEGATION, sentence, re.I):
            continue
        yield sentence


def hold_notes(project, prompt):
    """Holds whose condition the message may speak to: one short note each, so Claude decides whether
    the person said it has happened (and writes a retire block) or not. The plugin never ends a hold
    from wording; git facts (a branch merged, a PR, a date) end them at session start."""
    said = {ledger.stem(w) for w in re.findall(r"[a-z][a-z0-9-]{2,}", prompt.lower())}
    notes = []
    for record in ledger.records(project):
        until = (record["meta"].get("until") or "").strip()
        words = condition_words(project, record, until)
        if ledger.is_active(record) and until.lower() not in ("", "none") and words and all(w in said for w in words):
            notes.append(f"This may end the hold {record['id']} (until {until}). If the person says it has happened, "
                         f"end it with a retire block (it takes effect at once, for the rest of this turn): "
                         f"```nsit-memory\nretire: {record['id']}\nwhy: <what happened>\n```. If not, leave it.")
    return notes


def word_cut(text, limit):
    """Text cut to about `limit` characters at a word boundary, never mid-token."""
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut + "…"


def task_reminders(project, prompt):
    """Lines for active records that apply to a kind of task ("when deploying") the message names."""
    stems = {ledger.stem(w) for w in re.findall(r"[a-z][a-z0-9-]{2,}", prompt.lower())}
    return [serve.line_for(r)[2:] for r in ledger.records(project)
            if ledger.is_active(r) and set(ledger.task_words(r)) & stems]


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
    # Every message is kept (redacted) for the session, so a block Claude writes on its own (the standing
    # instruction) still has the person's words: source, and what a correction replaces.
    secrets = redact.known_secrets(project)
    own = contradict.contradicted_line(protect.person_lines(project), prompt)
    message = {"session": data.get("session_id"), "since": time.time(), "who": ledger.who(project),
               "when": ledger.today(), "words": redact.redact(prompt, secrets)[:MAX_WORDS],
               "own_line": [own[0], redact.redact(own[1], secrets)] if own else None,
               "own_hash": contradict.line_hash(own[1]) if own else None,
               "own_new": exact_replacement(own, prompt, secrets)}
    ledger.save_state(project, "message.json", message)
    notes = []
    recent = ledger.load_state(project, "recent.json") or {}
    ledger.clear_state(project, "recent.json")  # only the very next message can add to it
    update = recent.get("id") if recent.get("session") == data.get("session_id") and re.search(CONDITION, prompt, re.I) else None
    if update and (project / ledger.LEDGER_DIR / f"{update}.md").exists():
        fired = True
        notes.append(f"never-say-it-twice: this may add a condition or timing to the memory just kept ({update}). "
                     f"If so, end your reply with an updated nsit-memory block that includes it, with replaces: {update}.")
    else:
        update = None
    if fired:
        # The person's CLAUDE.md line a correction contradicts was found above, before Claude may edit it,
        # so the record can name it either way (see on_stop.py). Everything stored is redacted.
        ledger.save_state(project, "pending.json", {**message, "asked": False, "update": update})
        if not update:
            notes.append("never-say-it-twice: this message may hold a decision, rule or correction worth "
                         "keeping. If it does, end your reply with the nsit-memory block; otherwise the plugin (not "
                         "the person) will ask you when your reply ends; there's no need to ask the person for permission.")
    ledger.clear_state(project, "held_denied.json")  # holds that denied an edit, this message only
    holds = hold_notes(project, prompt)
    if holds:
        notes.append("never-say-it-twice: " + " ".join(holds))
    tasks = task_reminders(project, prompt)
    if tasks:
        notes.append("Kept memory for this task:\n" + "\n".join(f"- {t}" for t in tasks[:3]))
    reminders = scoped_reminders(project, prompt)
    if reminders:
        notes.append("Kept memory for the paths named here:\n" + "\n".join(f"- {r}" for r in reminders))
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": "\n\n".join(notes)}}))


if __name__ == "__main__":
    ledger.safely(main)
