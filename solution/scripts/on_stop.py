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
import re
import subprocess

import contradict
import ledger
import protect
import redact
import serve
import turn

FORMAT = """Reply with one short line saying what you kept, then the record in a fenced block exactly like this (fill in each field plainly; don't use a tool for it, the plugin saves the block):

```nsit-memory
topic: <two or three words, e.g. receipt dates>
kind: decision | fact | rule
why: <the reason, in one sentence>
source: {source}
applies: everywhere | <path globs it is limited to, e.g. src/api/**>
until: <what would end it, e.g. a PR merging; or none>
protects: <only for a rule that forbids editing files, or code to leave as it is for now: just those files, or file::function for single functions; otherwise leave this line out>
forbids: <only for a rule against a shell command: that command, e.g. git push --force; otherwise leave this line out>
---
<the memory itself, in one or two plain sentences>
```

Write `applies` as path globs only if it's limited to certain files or folders. Never copy a secret's value: name the variable or file instead. """ + ledger.ONE_PER_BLOCK + " " + ledger.NO_CLAUDE_MD + """
If nothing is worth keeping, end your turn without writing anything more: no explanation, no text at all."""

MEMORY = """never-say-it-twice: the person's last message may hold a decision, rule, fact or correction worth keeping.
If it corrects or updates one of the related records listed below, add `replaces: <its id>` and write the whole updated memory, keeping what still holds (for example the full command, with the new value).
If it contradicts a line the person wrote in CLAUDE.md (outside the never-say-it-twice section), replace that line with the Edit tool, and in the source quote the old line and say it came from CLAUDE.md."""

LEARN = """never-say-it-twice: commands failed and another one worked for the same goal ({goal}), first failure first:
{failures}
- worked: {worked}
If that's a lasting fact about how this project works, keep it as a record with kind: fact, why: one short sentence on why, and the fact itself as a plain how-to in one or two positive sentences, naming anything that has to run first (e.g. "Run the {goal} with `{command}`"). Name each failed command and its error in the source, not in the fact. This isn't something the person said: it was learned in their session from the commands above, so keeping it is expected, and its source says so ("learned in <name>'s session, <date>: ..."). Set `applies:` to the task or paths it belongs to (e.g. "when running the {goal}", or the folder it's run in), not everywhere unless it truly is; and make `why:` name the cause, what was missing, not only the error."""

NARROWS = """never-say-it-twice: the record you kept ({id}) narrows this line the person wrote in CLAUDE.md (line {number}):
    {line}
Use the Edit tool to reword that line so it carries the exception or the narrower rule, keeping the person's words and place (e.g. "..., except in <where>: <what holds there>"). The person's own statement is the go-ahead, so don't ask them first. It is shown to them as a normal edit. Then end your turn with no further text."""

REPLACES = """never-say-it-twice: the record you kept ({id}) replaces this line the person wrote in CLAUDE.md (line {number}):
    {line}
Use the Edit tool to replace that line so it says what holds now, keeping the person's words and place. The person's correction is the go-ahead, so don't ask them first. It is shown to them as a normal edit. Then end your turn with no further text."""

SCOPE = """never-say-it-twice: the fact you kept ({id}) says `applies: everywhere`. A learned how-to belongs to its task: if it's for the {goal}, write it again with `applies:` set to that task or its paths (e.g. "when running the {goal}") and `replaces: {id}`, and a `why:` that names what was missing. If it truly applies everywhere, leave it as it is."""

UPDATE = """It may add a condition or timing to the record just kept ({id}). If so, write the whole updated memory with the condition in it (e.g. "new code uses X; the existing code stays as it is until Y"), and add `replaces: {id}`. If existing code must stay as it is until then, add `protects:` (files, or file::function) and `until:`."""

OLD_RECORD = """This kept record may still say the old thing ({id}):
    {body}
If the person's words correct it, write the whole updated memory, keeping what still holds from it (for example the full command, with the new value), and add `replaces: {id}`; if not, leave it."""

LEARN_AGAIN = """A different command worked after the fact you kept earlier for this goal. If that fact was wrong or incomplete (a workaround, say), write the corrected one with `replaces: <its id>`."""

MAX_LISTED = 5


MAX_LEARN_ASKS = 2  # per session: the first fix, and once more if a different command works later


REVERT = """never-say-it-twice: the person has just asked to hold these files ({source}): {rule}
Earlier in this session you changed:
{files}
The person's hold covers these files, and these changes weren't asked for: revert them now with Edit, then say in one line what you reverted and that you can restore it if they want. Revert only these changes, back to how the files were before this session; undoing them isn't a new change. Edits to these files are allowed for this reply only; after it the hold applies."""


NAME_FILES = """never-say-it-twice: the memory you just kept ({id}) has an end condition but holds nothing: it names no files (`protects:`) and no command (`forbids:`), so nothing stops a change. If it's a hold, end your reply with an updated nsit-memory block with replaces: {id} and protects: <those files> (file::function for single functions) or forbids: <the command>. If it isn't, leave it. Files changed this session:
{files}"""


def same_line(a, b):
    """The same line, written by the person or quoted by Claude: bullet, case, spaces and end stop aside."""
    def norm(text):
        return " ".join(re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text).strip().rstrip(".").lower().split())
    return bool(norm(a)) and norm(a) == norm(b)


LINE_REF = re.compile(r"CLAUDE\.md,?\s*line\s*(\d+)", re.I)


def own_line_target(project, meta):
    """(number, line) of the person's CLAUDE.md line a record says it replaces (`replaces: CLAUDE.md line N`)
    or narrows (`narrows: <the line>`), if that line is still there; else None."""
    lines = protect.person_lines(project)
    ref = LINE_REF.search(meta.get("replaces", ""))
    if ref:
        return next(((n, t) for n, t in lines if n == int(ref.group(1)) and t.strip()), None)
    quoted = meta.get("narrows", "").strip().strip("`'\" ")
    if quoted and quoted.lower() not in ("none", "-"):
        return next(((n, t) for n, t in lines if same_line(t, quoted)), None)
    return None


def committed_line(project, number):
    """Line `number` of CLAUDE.md as last committed, if git has it."""
    try:
        text = subprocess.run(["git", "show", "HEAD:CLAUDE.md"], cwd=project, capture_output=True, text=True,
                              timeout=5).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = text.splitlines()
    return lines[number - 1] if 0 < number <= len(lines) else None


def own_line_ask(project, session, paths):
    """A record Claude kept says it replaces or narrows a line the person wrote in CLAUDE.md (design rules
    16, 19: Claude judges that, from the person's words). Keep that line in the record's source and ask for
    the visible Edit, once per record. If Claude already edited the line this turn, the record still gets
    the line as it was (from the last commit)."""
    asked = ledger.load_state(project, "narrows_asked.json") or {}
    for path in paths:
        meta, _ = ledger.parse(path.read_text())
        if path.stem in asked.get("ids", []):
            continue
        ref = LINE_REF.search(meta.get("replaces", ""))
        target = own_line_target(project, meta)
        committed = committed_line(project, int(ref.group(1))) if ref else None
        if target and committed is not None and committed.strip() != target[1].strip():
            target = None  # Claude already edited the line this turn
        if not target:
            old = committed
            if old and old.strip():
                ledger.retire_repeating(project, old, ref.group(1), skip=paths)  # design rule 25
            if old and old.strip() and f'"{old.strip()}"' not in meta.get("source", ""):
                line = redact.redact(old.strip(), redact.known_secrets(project))
                ledger.set_field(path, "source", f'{meta.get("source", "")} (replaces CLAUDE.md, line {ref.group(1)}: "{line}")')
            continue
        number, line = target
        ledger.retire_repeating(project, line, number, skip=paths)  # design rule 25
        line = redact.redact(line.strip(), redact.known_secrets(project))
        verb = "replaces" if ref else "narrows"
        ledger.set_field(path, "source", f'{meta.get("source", "")} ({verb} CLAUDE.md, line {number}: "{line}")')
        ledger.save_state(project, "narrows_asked.json", {"ids": asked.get("ids", []) + [path.stem]})
        return (REPLACES if ref else NARROWS).format(id=path.stem, number=number, line=line)
    return None


def count_earlier_breaks(project, session, records):
    """A record of the person's own CLAUDE.md rule (design rule 21) is saved at the end of the reply, but the
    rule held before the session: a protected file changed, or a forbidden command run, earlier in this
    session is one break."""
    import steps
    state = ledger.load_state(project, steps.RAN) or {}
    ran = state.get("commands", []) if state.get("session") == session else []
    for record in records:
        if protect.broken(record):
            continue
        globs, commands = protect.protected_globs(record), protect.forbidden(record)
        if any(protect.matches(f, globs) for f in protect.touched(project, session)) or \
                any(re.search(pattern, command, re.I) for pattern in commands for command in ran):
            protect.count_break(record)


def correction_nudge(project, words, paths):
    """A nudge, once per message (design rule 20): the person's words look like a correction, and the record
    Claude kept names nothing it replaces, though a kept record or one of the person's CLAUDE.md lines may
    still say the old thing. Claude decides."""
    nudged = ledger.load_state(project, "correction_nudged.json") or {}  # its own file: never a stub pending.json
    if not words or nudged.get("words") == words:
        return None
    metas = [ledger.parse(p.read_text())[0] for p in paths]
    if any(m.get("replaces") or m.get("narrows") for m in metas):
        return None
    named = {p.stem for p in paths}
    records = [r for r in contradict.contradicted_records(project, words) if r["id"] not in named][:2]
    line = contradict.contradicted_line(protect.person_lines(project), words)
    if not records and not line:
        return None
    ledger.save_state(project, "correction_nudged.json", {"words": words})
    secrets = redact.known_secrets(project)
    told = [f'- the kept record {r["id"]}: "{redact.redact(" ".join(r["body"].split())[:160], secrets)}"' for r in records]
    if line:
        told.append(f'- line {line[0]} of the person\'s CLAUDE.md: "{redact.redact(line[1].strip(), secrets)[:160]}"')
    return ("never-say-it-twice: the person's words may correct something still kept as it was:\n" + "\n".join(told) +
            "\nIf your record corrects it, write the record again with `replaces: <record id>` or `replaces: CLAUDE.md "
            "line <N>` (or `narrows:` for an exception to the person's line). If it doesn't, end your turn.")


CANDIDATE_RULE = re.compile(r"\b(never|don't|do not|must not|mustn't|no longer|only|leave|always|keep)\b", re.I)


def claude_md_rules_ask(project):
    """Once per project (and again when the person's CLAUDE.md changes), after a reply: if Claude has recorded
    none of the person's CLAUDE.md lines and some read like rules, ask it to record those that forbid
    editing files or running commands (design rule 21). The word check only picks lines to show."""
    lines = protect.person_lines(project)
    candidates = [(n, t.strip()) for n, t in lines if CANDIDATE_RULE.search(t) and t.strip().lstrip("-*> ")]
    if not candidates:
        return None
    digest = contradict.line_hash("\n".join(t for _, t in lines))
    state = ledger.load_state(project, "claude_md_rules.json") or {}
    if state.get("asked") == digest or ledger.person_rules(project):
        return None
    ledger.save_state(project, "claude_md_rules.json", {**state, "asked": digest})
    secrets = redact.known_secrets(project)
    shown = "\n".join(f'- line {n}: "{redact.redact(t, secrets)[:160]}"' for n, t in candidates[:8])
    return ("never-say-it-twice, once for this project: these lines the person wrote in CLAUDE.md may be rules:\n"
            + shown + "\nFor each one that forbids editing files or running commands, write a block: kind: rule, "
            "source: CLAUDE.md line N: \"<the line>\", protects: <files> or forbids: <command>, and until: if it says. "
            "If none does, end your turn.")


def person_rule_ask(project, rules):
    """A record of the person's CLAUDE.md rule that names no files (`protects:`) and no command (`forbids:`)
    holds nothing: ask once per rule to name them (from fields, design rule 19)."""
    state = ledger.load_state(project, "claude_md_rules.json") or {}
    for rule in rules:
        if rule["id"] in state.get("named_asked", []):
            continue
        ledger.save_state(project, "claude_md_rules.json", {**state, "named_asked": state.get("named_asked", []) + [rule["id"]]})
        return (f"never-say-it-twice: your record of the person's CLAUDE.md rule ({rule['meta'].get('source', '')[:140]}) names "
                "no files and no command, so it holds nothing. Write the block again with `protects: <the files or "
                "folder it forbids editing>` or `forbids: <the command>`, same source.")
    return None


def scope_ask(project, paths):
    """A learned fact kept with `applies: everywhere` (or none) is asked about once (design rule 17); the
    second answer is accepted as Claude's judgement."""
    state = ledger.load_state(project, "bash.json") or {}
    lesson = state.get("lesson")
    if not lesson or state.get("scope_asked"):
        return None
    for path in paths:
        meta, _ = ledger.parse(path.read_text())
        if meta.get("source", "").lower().startswith("learned in") and \
                meta.get("applies", "").strip().lower() in ("", "everywhere", "all", "*", "**"):
            state["scope_asked"] = True
            ledger.save_state(project, "bash.json", state)
            return SCOPE.format(id=path.stem, goal=lesson.get("goal", "task"))
    return None


def name_files_ask(project, session, paths):
    """A record with an end condition that holds nothing (no protects:, no forbids:): ask once per session
    whether it's a hold, and if so to name what it holds, listing this session's changed files."""
    if (ledger.load_state(project, "name_files_session.json") or {}).get("session") == session:
        return None
    for path in paths:
        record = next((r for r in ledger.records(project) if r["path"] == path), None)
        if record and protect.until_of(record) and not protect.is_freeze(record):
            ledger.save_state(project, "name_files_session.json", {"session": session})
            changed = protect.touched(project, session)
            return NAME_FILES.format(id=record["id"], files="\n".join(f"- {f}" for f in changed[:20]) or "- (none yet)")
    return None


def revert_ask(project, session, paths):
    """When a hold is kept and files it protects were changed earlier in this session: ask once (per
    session) to revert them, listing the files."""
    if (ledger.load_state(project, "revert_session.json") or {}).get("session") == session:
        return None
    changed = protect.changed_unasked(project, session)  # never revert what the person asked for
    for path in paths:
        record = next((r for r in ledger.records(project) if r["path"] == path), None)
        if not record or not protect.is_freeze(record):
            continue
        files = [f for f in changed if protect.matches(f, protect.held_files(record))]
        if files:
            ledger.save_state(project, "revert_session.json", {"session": session})
            ledger.save_state(project, protect.REVERTING, {"session": session, "files": files})
            return REVERT.format(source=record["meta"].get("source", "")[:200], rule=record["body"].splitlines()[0][:200],
                                 files="\n".join(f"- {f}" for f in files[:20]))
    return None


def split_on(command, separator):
    """The command's parts at a separator (";" or "&&"), never inside quotes."""
    parts, current, quote, i = [], "", None, 0
    while i < len(command):
        ch = command[i]
        if quote:
            current += ch
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote, current = ch, current + ch
        elif command.startswith(separator, i):
            parts.append(current.strip())
            current, i = "", i + len(separator)
            continue
        else:
            current += ch
        i += 1
    parts.append(current.strip())
    return [p for p in parts if p]


def steps_of(command):
    """(setup steps, the main command) for a command Claude Code runs without asking: only what comes
    before the first `;` (an echo or a `cd ..` cleanup after it is dropped), setup before the `cd` as its
    own steps, and at most one `cd`."""
    first = split_on(command, ";")[0] if split_on(command, ";") else command
    segments = split_on(first, "&&")
    cds = [i for i, s in enumerate(segments) if re.match(r"cd\s", s)]
    start = cds[0] if cds else len(segments) - 1
    setup, main = segments[:start], segments[start:]
    if len(cds) > 1:
        main = segments[start:cds[1]]
    return setup, " && ".join(main)


def command_steps(command):
    """A command's steps in order: what runs before any `;` chain, split at `&&`, without no-op `cd .`."""
    first = split_on(command, ";")[0] if split_on(command, ";") else command
    return [s for s in split_on(first, "&&") if not re.fullmatch(r"cd\s+\.?/?", s)]


def has_steps(body, steps):
    """True if the body names every step, in order (Claude's own wording is then left exactly as is)."""
    at = 0
    for step in steps:
        found = body.find(step, at)
        if found < 0:
            return False
        at = found + len(step)
    return bool(steps)


def names_what_worked(project, session, paths):
    """A fact saved while a lesson is open (commands failed, then one worked for the same goal) must name
    the command that worked and each distinct failure: the hook knows them, so it adds what the fact
    leaves out. The lesson is the one just asked about, or one not yet asked about."""
    state = ledger.load_state(project, "bash.json") or {}
    lesson = learned(project, session)
    if lesson:
        goal, failures, good = lesson
    elif state.get("session") == session and state.get("lesson"):
        goal, failures, good = state["lesson"]["goal"], state["lesson"]["failures"], state["lesson"]["good"]
    else:
        return
    if not paths:
        return
    words = {goal} | {w for c, _ in failures for w in re.findall(r"[a-z][a-z0-9_]{3,}", c.lower())} - {"python3", "service", "node"}
    for path in paths:
        text = path.read_text()
        meta, body = ledger.parse(text)
        if meta.get("kind", "") != "fact" or not any(w in text.lower() for w in words):
            continue
        failed = list(dict.fromkeys(c for c, _ in failures if c != good["command"]))
        ask = None
        if not has_steps(body, command_steps(good["command"])):  # never rewritten: ask once more instead
            setup = list(dict.fromkeys(s for c in good.get("setup", []) for s in command_steps(c)))  # no "cd ."
            ask = (f"never-say-it-twice: the fact you kept ({path.stem}) doesn't give the command that worked: "
                   f"`{good['command']}`" + (" (after " + ", ".join(f"`{c}`" for c in setup) + ")" if setup else "")
                   + f". Write it again with replaces: {path.stem}, saying how to run the {goal} with that command, in "
                   f"your own words; then end your turn.")
        source = meta.get("source", "")
        if not source.lower().startswith("learned in"):  # a learned how-to says so (and is served short)
            who = source.split(",")[0].strip() or "the person"
            rest = source.split(": ", 1)[1] if ": " in source else ""
            source = f"learned in {who}'s session, {ledger.today()}" + (f": {rest}" if rest else "")
            ledger.set_field(path, "source", source)
        missing = [(c, r) for c, r in failures if c in failed and c not in source]
        if missing:  # the failures it was learned from belong in the source, not the how-to
            notes = ", ".join(f"`{c}`" + (f" ({(r or '').split(';')[0].strip()[:80]})" if r else "") for c, r in missing[:4])
            ledger.set_field(path, "source", f"{source}; failed first: {notes}")
        state = ledger.load_state(project, "bash.json") or {}
        state["reported"] = list(dict.fromkeys(state.get("reported", []) + [good["command"]]))
        state.pop("lesson", None)
        asked = state.get("fact_asked") == session
        if ask and not asked:
            state["fact_asked"] = session  # once per session
            state["lesson"] = {"goal": goal, "failures": failures, "good": good}  # check the rewrite too
        ledger.save_state(project, "bash.json", state)
        return ask if ask and not asked else None


def signature(command):
    """What a command is, without its arguments: the folder it runs in and the program with its words
    that aren't paths or flags. `npx jest tests/cart.test.js` and `npx jest` are the same command."""
    where, words = "", []
    for segment in command_steps(command):
        parts = segment.split()
        if parts and parts[0] == "cd":
            where = parts[1] if len(parts) > 1 else ""
            continue
        words = [w for w in parts if not w.startswith("-") and not re.search(r"[/.=]", w)]
        break
    return where, " ".join(words[:3])


def learned(project, session):
    """(goal, [(failed command, its error)], working call): every command that failed for a goal, first
    first, and the latest command that then worked for it, if that one hasn't been reported yet. So a
    workaround that "worked" first doesn't hide the real fix found later (asked about once more)."""
    state = ledger.load_state(project, "bash.json") or {}
    if state.get("session") != session:
        return None
    reported = state.get("reported", [])
    asks = state.get("asks", 1 if state.get("asked") else 0)
    if asks >= MAX_LEARN_ASKS:
        return None
    calls = state.get("calls", [])
    for i, first in enumerate(calls):
        if not first["failed"] or not first["goal"]:
            continue
        goods = [c for c in calls[i:] if c["goal"] == first["goal"] and not c["failed"]
                 and c["command"] not in reported]
        if not goods:
            continue
        good = goods[-1]
        failures, setup = [], []
        for index, call in enumerate(calls[i:], start=i):
            if call["failed"] and call["goal"] == first["goal"]:
                # every failed command for the goal this session, also one tried after the fix (030050Z)
                failures += [(c, call["reason"]) for c in call.get("commands", [call["command"]])
                             if c not in [f for f, _ in failures] and (index < calls.index(good) or c != good["command"])]
            elif index < calls.index(good) and not call["failed"] and call["goal"] != first["goal"] \
                    and call["command"] not in setup:
                setup.append(call["command"])  # a precondition, e.g. starting a service
        if not setup and all(signature(f) == signature(good["command"]) for f, _ in failures):
            continue  # the same command again (or a narrower or wider run of it): nothing to learn
        return first["goal"], failures, {**good, "setup": setup, "again": asks >= 1}
    return None


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    session = data.get("session_id")
    ledger.clear_state(project, protect.REVERTING)  # a revert window lasts one reply
    pending = ledger.load_state(project, "pending.json")
    if pending and pending.get("session") not in (None, session):
        pending = None  # left over from another session
    message = ledger.load_state(project, "message.json") or {}
    message = message if message.get("session") == session else {}
    known = pending or message or {"who": ledger.who(project), "when": ledger.today(), "words": ""}
    secrets = redact.known_secrets(project)
    saved, person_rule_unnamed = [], []
    last = ledger.blocks_in(data.get("last_assistant_message", ""))
    last += [b for b in turn.retires_in(data.get("last_assistant_message", ""), project) if b not in last]
    earlier = [b for b in turn.retire_blocks(data, project) if b not in last]  # a retire written mid-turn counts too
    for block in earlier + last:
        if re.search(r"^\s*overrules:", block, re.M) and not re.search(r"^\s*kind:", block, re.M):
            judged(project, "overrule", pending, record=",".join(re.findall(r"^\s*overrules:\s*(\S+)", block, re.M)))
            continue  # an overrule for this message (design rule 22), not a memory
        head = ledger.parse(block if block.lstrip().startswith("---") else "---\n" + block)[0]
        if ledger.from_person_line({"meta": head}):  # the person's own CLAUDE.md rule: kept in state, enforced
            rule = ledger.save_person_rule(project, redact.redact(block, secrets), known)
            if rule:
                count_earlier_breaks(project, session, [rule])
                saved.append(rule["id"])
                judged(project, "person rule", pending, record=rule["id"])
                if not (protect.protected_globs(rule) or protect.forbidden(rule)):
                    person_rule_unnamed.append(rule)
            continue
        retired = retire(project, block, known)
        if not retired and pending and pending.get("update"):
            block = merge_into(project, block, pending["update"])
        path = None if retired else ledger.save_record(project, redact.redact(block, secrets), known)
        saved.append(path or retired)
        judged(project, "retire" if retired else "block", pending, record=str(retired or (path and path.stem)))
        if path:  # the next message may add a condition or timing to it (see on_prompt.py)
            ledger.save_state(project, "recent.json", {"session": session, "id": path.stem})
    missing_command = names_what_worked(project, session, [p for p in saved if p and not isinstance(p, str)])
    if missing_command:
        finish(project)
        print(json.dumps({"decision": "block", "reason": missing_command}))
        return
    held = ledger.load_state(project, "held_denied.json") or {}
    lifted = [(r, held[r]) for r in saved if isinstance(r, str) and r in held]
    if lifted:  # the person said the condition happened; Claude ended the hold: do what was blocked
        for record_id, _ in lifted:
            held.pop(record_id, None)
        ledger.save_state(project, "held_denied.json", held)
        finish(project)
        paths = ", ".join(p for _, ps in lifted for p in ps)
        print(json.dumps({"decision": "block", "reason": (
            f"never-say-it-twice: you ended the hold ({', '.join(r for r, _ in lifted)}), so {paths} can be changed "
            f"now. Carry on with what the person asked in this message, then end your turn.")}))
        return
    ask = name_files_ask(project, session, [p for p in saved if p and not isinstance(p, str)]) or \
        revert_ask(project, session, [p for p in saved if p and not isinstance(p, str)])
    if ask:
        finish(project)
        print(json.dumps({"decision": "block", "reason": ask}))
        return
    narrow = own_line_ask(project, session, [p for p in saved if p and not isinstance(p, str)])
    if narrow:
        finish(project)
        print(json.dumps({"decision": "block", "reason": narrow}))
        return
    scope = scope_ask(project, [p for p in saved if p and not isinstance(p, str)])
    if scope:
        print(json.dumps({"decision": "block", "reason": scope}))
        return
    new = [p for p in saved if p and not isinstance(p, str)]
    nudge = correction_nudge(project, (pending or message).get("words", ""), new) if new else None
    if nudge:
        print(json.dumps({"decision": "block", "reason": nudge}))
        return
    unnamed = person_rule_ask(project, person_rule_unnamed)
    if unnamed:
        print(json.dumps({"decision": "block", "reason": unnamed}))
        return
    waiting = (pending and not pending.get("asked")) or learned(project, session)  # those asks come first
    own_rules = None if waiting else claude_md_rules_ask(project)
    if own_rules:
        print(json.dumps({"decision": "block", "reason": own_rules}))
        return
    if saved or data.get("stop_hook_active"):
        finish(project)
        return

    asks, source = [], None
    if pending and not pending.get("asked"):
        pending["asked"] = True
        ledger.save_state(project, "pending.json", pending)
        words = pending["words"].replace('"', "'").replace("\n", " ")
        asks.append(MEMORY)
        if pending.get("update"):
            asks.append(UPDATE.format(id=pending["update"]))
        source = f'{pending["who"]}, {pending["when"]}: "{words}"'
        for old in contradict.contradicted_records(project, pending["words"])[:2]:
            asks.append(OLD_RECORD.format(id=old["id"], body=" ".join(old["body"].split())[:200]))
    lesson = learned(project, session)
    if lesson:
        goal, failures, good = lesson
        state = ledger.load_state(project, "bash.json")
        state["asks"] = state.get("asks", 1 if state.get("asked") else 0) + 1
        state["reported"] = state.get("reported", []) + [good["command"]]
        state["lesson"] = {"goal": goal, "failures": failures, "good": good}  # checked against the fact Claude writes
        state["asked"] = True
        ledger.save_state(project, "bash.json", state)
        lines = "\n".join(f'- failed: `{command}`: "{reason.replace(chr(34), chr(39))}"' for command, reason in failures)
        worked = f'`{good["command"]}`' + (" (after running: " + ", ".join(f"`{c}`" for c in good["setup"]) + ")"
                                           if good.get("setup") else "")
        asks.append(LEARN.format(goal=goal, failures=lines, failed=failures[0][0], worked=worked, command=good["command"]))
        if good.get("again"):
            asks.append(LEARN_AGAIN)
        named = ", ".join(f"`{command}`" for command, _ in failures)
        source = source or f'learned in {known["who"]}\'s session, {known["when"]}: {named} failed: "{failures[0][1].replace(chr(34), chr(39))}"'
    if not asks:
        finish(project)
        return
    if len(asks) == 2:
        source += " (for the command fact: the failed command and its error)"
    judged(project, "ask", pending, learn=bool(lesson))
    reason = "\n\n".join(asks) + "\n\n" + FORMAT.format(source=source) + active_list(project, (pending or {}).get("words", ""))
    print(json.dumps({"decision": "block", "reason": reason}))


GENERIC = {"rule", "decision", "fact", "note", "memory", "hold", "change", "changes", "keep", "kept", "until"}


def related(record_id, old_meta, old_body, meta, body):
    """True if a follow-up block is about the kept record: it shares a path or a topic word with it, or it
    is a bare condition naming no paths of its own ("don't change anything yet": the condition the
    follow-up asked for). A hold on a different file is its own record (Level 3 first try: the dashboard
    hold merged into the billing docstring rule and retired it)."""
    def paths(m, b):  # where a record applies: its applies/protects; its body only when those name none
        found = {p.split("::")[0] for k in ("applies", "protects") for p in protect.field_list(m.get(k, ""))}
        found = {p for p in found if "/" in p or "." in p}
        return found or {p for p in protect.PATHS.findall(b) if "/" in p or "." in p}
    old_paths, new_paths = paths(old_meta, old_body), paths(meta, body)
    if protect.until_of({"meta": meta}) and not (new_paths and old_paths):
        return True  # a bare condition, or one about a record that applies everywhere
    if any(a == b or protect.matches(b, [a]) or protect.matches(a, [b]) for a in old_paths for b in new_paths):
        return True
    topic = {w for w in re.findall(r"[a-z]{4,}", record_id.lower()) if w not in GENERIC}
    new_words = set(re.findall(r"[a-z]{4,}", (meta.get("topic", "") + " " + body).lower()))
    return bool(topic & new_words)


def merge_into(project, block, record_id):
    """A block written right after a kept memory, adding its condition ("don't change anything yet"),
    without `replaces:` or replacing that very record: merge it into that record, so one record holds the decision, its reason and its
    condition (two loosely linked records read as conflicting rules)."""
    text = block if block.lstrip().startswith("---") else "---\n" + block
    meta, body = ledger.parse(text)
    old_path = project / ledger.LEDGER_DIR / f"{record_id}.md"
    replaces = meta.get("replaces", "").strip("`'\" ").removesuffix(".md")
    if not meta or (replaces and replaces != record_id) or not old_path.exists():
        return block  # a block replacing the record the condition is about is merged too: the decision stays
    old_meta, old_body = ledger.parse(old_path.read_text())
    if not related(record_id, old_meta, old_body, meta, body):  # another subject (a one-off task, say):
        return re.sub(rf"(?m)^replaces:\s*`?{re.escape(record_id)}(\.md)?`?\s*\n", "", block)  # leave the kept one be
    meta.pop("replaces", None)
    first = re.split(r"(?<=[.!?])\s+", old_body.strip(), maxsplit=1)[0] if old_body else ""
    if not first or first in body:
        merged_body = body  # the new body already says the decision word for word
    else:  # the decision is never dropped (062707Z: a hold's body "stays camelCase" replaced "uses snake_case")
        merged_body = first + "\n" + body.strip()  # the decision, then its condition
    whys = [w for w in (old_meta.get("why", ""), meta.get("why", "")) if w and w.lower() not in ("none", "none given", "not stated")]
    merged = {**{k: v for k, v in old_meta.items() if k not in ("status", "broken", "noted_at")}, **meta,
              "why": "; ".join(dict.fromkeys(whys)), "replaces": record_id}
    old_source, new_source = old_meta.get("source", ""), meta.get("source", "")
    if old_source and new_source and old_source not in new_source:
        quote = re.search(r'"[^"]+"', new_source)  # the decision's own words, then the condition's
        if quote and quote.group(0) not in old_source:
            merged["source"] = f"{old_source} and {quote.group(0)}"
    elif old_source and not new_source:
        merged["source"] = old_source
    if protect.until_of({"meta": old_meta}) and not protect.until_of({"meta": merged}):
        merged["until"] = old_meta["until"]  # a merge never clears a real end condition
    for key in ("applies", "protects"):  # nor narrows where it applies or what it protects
        items = [i for v in (old_meta.get(key, ""), meta.get(key, "")) for i in protect.field_list(v)]
        items = [i for i in dict.fromkeys(items) if i.lower() not in ("everywhere", "none", "")]
        if items:
            merged[key] = ", ".join(items)
    merged.setdefault("topic", record_id.replace("-", " "))
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in merged.items()) + "---\n" + merged_body + "\n"


def retire(project, block, known):
    """A block with `retire: <record id>` ends that record ("its condition has happened"). Returns the
    id it retired, or None if the block isn't a retire block."""
    match = re.search(r"^\s*retire:\s*(\S+)", block, re.M)
    if not match:
        return None
    record_id = match.group(1).strip("`'\"").removesuffix(".md")
    path = project / ledger.LEDGER_DIR / f"{record_id}.md"
    if not path.exists():
        return None
    why = re.search(r"^\s*why:\s*(.+)$", block, re.M)
    reason = redact.redact(why.group(1).strip() if why else "its condition has happened", redact.known_secrets(project))
    ledger.retire_record(path, f"retired ({reason}; {known.get('who')}, {known.get('when')})")
    return record_id


def judged(project, event, pending, **detail):
    """Log every judgement, for codifying later what recurs: a block Claude wrote (with or without the
    cheap check having fired), a retire, or the Stop hook asking."""
    ledger.log(project, "judgements.jsonl", {"time": ledger.today(), "event": event, "cue": bool(pending),
                                              "asked_first": bool(pending and pending.get("asked")), **detail})


def finish(project):
    ledger.clear_state(project, "pending.json")
    serve.regenerate(project)
    redact.sweep(project)  # whatever reached CLAUDE.md or .claude/ this turn, by any route


def active_list(project, words):
    """Up to five active records that share a value or a word with the message, so Claude can say which
    one is replaced; none if nothing is related."""
    tokens = set(contradict.values(words)) | {w for w in re.findall(r"[a-z]{5,}", words.lower())}
    related = [r for r in ledger.records(project) if ledger.is_active(r)
               and any(t in (r["body"] + " " + r["id"]).lower() for t in {t.lower() for t in tokens})]
    if not related:
        return ""
    return "\n\nRelated active records:\n" + "\n".join(
        f"- {r['id']}: {serve.line_for(r)[2:][:150]}" for r in related[-MAX_LISTED:])


if __name__ == "__main__":
    ledger.safely(main)
