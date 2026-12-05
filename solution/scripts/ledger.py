"""The ledger: one small Markdown file per memory in the project's .claude/memory/, with front matter.

    ---
    kind: decision | fact | rule
    why: <the reason, in a sentence>
    source: <who>, <when>: "<the words>"
    applies: everywhere | <globs, e.g. src/api/**>
    until: <what ends it, or none>
    status: active | retired (<reason>) | replaced by <id>
    broken: 0
    ---
    <the memory, in one or two plain sentences>

The ledger is plain text in the project, committed with it, so git is its history. The plugin's own
working state (a pending note between a message and the end of the reply, and the spotting log)
sits next to it in .claude/never-say-it-twice/, which ignores itself in git.
"""
import datetime
import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

LEDGER_DIR = Path(".claude") / "memory"
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "vendor", "dist", "build", "target",
             ".next", ".cache", "coverage", "bower_components"}
STATE_DIR = Path(".claude") / "never-say-it-twice"
EVERYWHERE = {"", "everywhere", "all", "project", "the project", "whole project", "global"}


OFF_LINE = ("never-say-it-twice: memory is off this session because {hook} failed ({error}). Your work isn't "
            "affected; details are in .claude/never-say-it-twice/errors.jsonl.")


def safely(main):
    """Run a hook's main() so that it can never break Claude's session: on any error it exits 0 and never
    blocks. It isn't silent (G5-5): the person sees one line per session saying memory is off and why, and
    the rest of that session's hooks do nothing (see read_input)."""
    try:
        main()
    except Exception as error:  # noqa: BLE001  a hook must fail safe, whatever went wrong
        hook, kind = Path(sys.argv[0]).name or "a hook", type(error).__name__
        session = INPUT.get("session_id")
        first = True
        try:
            project = project_dir(INPUT)
            log(project, "errors.jsonl", {"time": today(), "hook": hook, "error": kind})
            off = load_state(project, OFF)
            first = off is None or off.get("session") != session  # once per session, also with no session id
            if first:
                save_state(project, OFF, {"session": session, "hook": hook, "error": kind, "time": today()})
        except Exception:  # noqa: BLE001  the state folder may be unwritable: still say it, once here
            pass
        if first:
            try:
                print(json.dumps({"systemMessage": OFF_LINE.format(hook=hook, error=kind)}))
            except Exception:  # noqa: BLE001
                pass
    sys.exit(0)


START = "<!-- never-say-it-twice:start -->"
END = "<!-- never-say-it-twice:end -->"


def person_lines(project):
    """[(line number, text)] for the lines the person wrote in CLAUDE.md: everything outside the
    plugin's marked section."""
    path = Path(project) / "CLAUDE.md"
    if not path.exists():
        return []
    found, inside = [], False
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), start=1):
        if line.strip() == START:
            inside = True
        elif line.strip() == END:
            inside = False
        elif not inside and line.strip():
            found.append((number, line))
    return found


def walk(project, limit=5000):
    """Every file in the project, skipping vendor and build folders as it goes (so a hook stays fast in
    a big repo). Stops after `limit` files."""
    count = 0
    for root, dirs, files in os.walk(project):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            yield Path(root) / name
            count += 1
            if count >= limit:
                return


INPUT = {}  # this hook run's input, for safely() to name the session
OFF = "off.json"  # a session in which a hook failed: memory is off for the rest of it (G5-5)


def read_input():
    """The hook's JSON input from stdin, or {} if there is none. If a hook already failed in this session,
    memory is off for the rest of it (the person was told once): exit quietly."""
    raw = sys.stdin.read()
    if not raw.strip():
        sys.exit(0)  # no input: nothing to do, and nothing to say (pre-submit review)
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        data = {}
    INPUT.clear()
    INPUT.update(data if isinstance(data, dict) else {})
    session = INPUT.get("session_id")
    if session and (load_state(project_dir(INPUT), OFF) or {}).get("session") == session:
        sys.exit(0)
    return data


def project_dir(data):
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()


def parse(text):
    """(front matter as a dict, body) for a record; ({}, text) if it has no front matter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    meta = {}
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return meta, "\n".join(lines[index + 1:]).strip()
        key, sep, value = line.partition(":")
        if sep and key.strip() and not key.startswith(" "):
            meta[key.strip().lower()] = value.strip()
    return {}, text


def records(project):
    """Every record in the ledger, oldest first: [{"id", "path", "meta", "body"}]."""
    folder = project / LEDGER_DIR
    found = []
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        meta, body = parse(path.read_text(errors="replace"))
        if meta:
            found.append({"id": path.stem, "path": path, "meta": meta, "body": body})
    return found


FENCE = re.compile(r"```nsit-memory[ \t]*\n(.*?)```", re.S)
SLUG = re.compile(r"[^a-z0-9]+")


def blocks_in(text):
    """The records Claude put in its reply, as ```nsit-memory fenced blocks."""
    return [block.strip() for block in FENCE.findall(text or "")]


RECORD_ID = re.compile(r"[A-Za-z0-9_.-]+")


def record_path(project, record_id, folder=None):
    """The record file for an id, or None if the id isn't a plain record name or would leave the folder.
    Every id that comes from a block, a field or state goes through here before any read, move or delete
    (pre-submit review: `retire: ../../NOTES` moved NOTES.md out of the project root)."""
    record_id = str(record_id or "").strip().strip("`'\"").removesuffix(".md")
    if not RECORD_ID.fullmatch(record_id) or ".." in record_id or record_id.startswith("."):
        return None
    base = (Path(project) / (folder or LEDGER_DIR)).resolve()
    path = (base / f"{record_id}.md").resolve()
    return path if path.parent == base else None


CANDIDATE_RULE = re.compile(r"\b(never|don't|do not|must not|mustn't|no longer|only|leave|always|keep)\b", re.I)


def unrecorded_rule_lines(project, text):
    """[(number, line)] of the person's CLAUDE.md lines that read like rules (a word check, used only to
    pick lines to show) and name a path or command that `text` names too, while Claude has recorded none of
    the person's rules (design rule 21: asked as context, never as a Stop block; pre-submit review)."""
    if person_rules(project):
        return []
    found = []
    for number, line in person_lines(project):
        if not CANDIDATE_RULE.search(line):
            continue
        named = re.findall(r"`([^`]+)`", line) + re.findall(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.*-]*|[\w-]+\.[a-z]{2,4})(?![\w/])", line)
        if any(n.strip(".,;:") and n.strip(".,;:") in text for n in named):
            found.append((number, line.strip()))
    return found


def from_person_line(record):
    """A record Claude made of a line the person wrote in CLAUDE.md (design rule 21): it exists to hold the
    rule, not to serve it; the person's line is already in CLAUDE.md."""
    return bool(re.match(r"\s*CLAUDE\.md,?\s*line\s*\d+", record["meta"].get("source", ""), re.I))


PERSON_RULES = "person_rules.json"


def person_rules(project):
    """Claude's records of rules the person wrote in their own CLAUDE.md (design rule 21). They're kept in the
    plugin's state, not the memory folder: they exist to hold the rule, and the person's line already says it
    (G5 regression 114228Z: a copy in .claude/memory read as a duplicate)."""
    found = []
    for rule in (load_state(project, PERSON_RULES) or {}).get("rules", []):
        found.append({"id": rule["id"], "path": None, "person_rule": True, "meta": dict(rule["meta"]), "body": rule["body"],
                      "project": str(project)})
    return found


def save_person_rule(project, block, known):
    """Keep a record of the person's own CLAUDE.md line; returns it (as a record dict), or None."""
    meta, body = parse(block if block.startswith("---") else "---\n" + block)
    if not meta or not body:
        return None
    number = re.search(r"line\s*(\d+)", meta.get("source", ""), re.I)
    record_id = f"claude-md-line-{number.group(1)}" if number else SLUG.sub("-", body[:30].lower()).strip("-")
    meta["source"] = f'{meta["source"].strip()} (recorded {known.get("when")})'
    for key, default in (("kind", "rule"), ("until", "none"), ("status", "active"), ("broken", "0")):
        meta.setdefault(key, default)
    meta["until"] = absolute_until(meta.get("until", "none"))
    meta.setdefault("noted_at", head(project))
    meta.pop("topic", None)
    state = load_state(project, PERSON_RULES) or {}
    rules = [r for r in state.get("rules", []) if r["id"] != record_id]
    rules.append({"id": record_id, "meta": meta, "body": body.strip()})
    save_state(project, PERSON_RULES, {"rules": rules})
    return next(r for r in person_rules(project) if r["id"] == record_id)


def update_person_rule(project, record_id, **fields):
    state = load_state(project, PERSON_RULES) or {}
    for rule in state.get("rules", []):
        if rule["id"] == record_id:
            rule["meta"].update({k: str(v) for k, v in fields.items()})
    save_state(project, PERSON_RULES, state)


def claude_md_lines(project):
    try:
        return (Path(project) / "CLAUDE.md").read_text(errors="replace").splitlines()
    except OSError:
        return []


def in_own_section(project, number):
    """True if line `number` of CLAUDE.md is inside the plugin's marked section (markers included)."""
    inside = False
    for index, line in enumerate(claude_md_lines(project), start=1):
        if line.strip() == START:
            inside = True
        if index == number:
            return inside
        if line.strip() == END:
            inside = False
    return False


def setting_keys(text):
    """The commands and KEY= settings a text states, with their values taken off: `make deploy TARGET=`."""
    return {re.sub(r"=\S+", "=", c) for c in line_commands(text) if "=" in c or len(c) >= 6}


def related(record, topic, meta, body):
    """True if an older record is about what a new one says: the same command or setting (its value may
    differ), or the same topic words."""
    if setting_keys(record["body"]) & setting_keys(body):
        return True
    return len(topic_words(record["id"], record["meta"]) & topic_words(topic, meta)) >= 2


def only_related(project, topic, meta, body):
    """The id of the one active record related to the new one; "" if none or more than one."""
    found = [r["id"] for r in records(project) if is_active(r) and related(r, topic, meta, body)]
    return found[0] if len(found) == 1 else ""


def served_record(project, number):
    """The record the plugin serves on line `number` of CLAUDE.md (inside its own section), or None."""
    path = Path(project) / "CLAUDE.md"
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return None
    if not 0 < number <= len(lines):
        return None
    inside = False
    for index, line in enumerate(lines, start=1):
        if line.strip() == START:
            inside = True
        elif line.strip() == END:
            inside = False
        elif index == number and inside:
            text = line.lower()
            for record in records(project):
                first = " ".join(record["body"].split())[:60].lower()
                if is_active(record) and first and first in " ".join(text.split()):
                    return record
    return None


TRAILING_FIELDS = ("replaces", "narrows", "protects", "forbids", "steps", "until", "applies", "why", "overrules")


def trailing_fields(meta, body):
    """Field lines Claude wrote after the `---`, at the end of the body ("replaces: <id>"), are read as fields
    and left out of the text (final-gate trace: a trailing `replaces:` never replaced the yarn record)."""
    lines = body.rstrip().splitlines()
    while lines:
        match = re.match(rf"\s*({'|'.join(TRAILING_FIELDS)}):\s*(\S.*)$", lines[-1])
        if not match:
            break
        meta.setdefault(match.group(1), match.group(2).strip())
        lines.pop()
    return meta, "\n".join(lines).strip()


def save_record(project, block, known):
    """Write one record from a reply block into the ledger. Hook code writes it, so no tool permission
    is needed (Claude Code asks before Claude edits anything under .claude/, even in acceptEdits).

    `known` holds what the hooks know for sure: who, when and the person's words. The source must
    name who and when; if Claude left them out, the known source is used instead. Missing fields get
    their defaults. A `replaces:` field marks that older record replaced by this one."""
    meta, body = parse(block if block.startswith("---") else "---\n" + block)
    if not meta or not body:
        return None
    meta, body = trailing_fields(meta, body)
    source = meta.get("source", "")
    if re.match(r"\s*CLAUDE\.md,?\s*line\s*\d+", source, re.I):
        meta["source"] = f"{source.strip()} (recorded {known.get('when')})"  # the person's own line (design rule 21)
    elif known.get("who", "") not in source or known.get("when", "") not in source:
        meta["source"] = f'{known.get("who")}, {known.get("when")}: "{known.get("words", "")}"'
    for key, default in (("kind", "decision"), ("applies", "everywhere"), ("until", "none"),
                         ("status", "active"), ("broken", "0")):
        meta.setdefault(key, default)
    if meta.get("why", "").strip().lower() in ("", "none", "none given", "not stated", "n/a", "-"):
        meta["why"] = "not stated by the person"  # honest, and the record still says something about why
    topic = SLUG.sub("-", (meta.pop("topic", "") or body[:40]).lower()).strip("-")[:40] or "memory"
    folder = project / LEDGER_DIR
    folder.mkdir(parents=True, exist_ok=True)
    path, n = folder / f"{topic}.md", 2
    same_topic = [path] if path.exists() else []
    while path.exists():
        path, n = folder / f"{topic}-{n}.md", n + 1
        same_topic += [path] if path.exists() else []
    replaces = meta.get("replaces", "").strip().strip("`'\" ")
    line_ref = re.search(r"CLAUDE\.md,?\s*line\s*(\d+)", replaces, re.I)
    number = int(line_ref.group(1)) if line_ref else 0
    if line_ref and in_own_section(project, number):  # the plugin's own section, never the person's line
        meta.pop("replaces", None)
        served = served_record(project, number)
        served = served if served and related(served, topic, meta, body) else None  # a drifted number: not that one
        replaces = served["id"] if served else only_related(project, topic, meta, body)
    elif line_ref and not 0 < number <= len(claude_md_lines(project)):
        meta.pop("replaces", None)  # no such line: ignored
        replaces = ""
    elif line_ref or re.search(r"CLAUDE\.md", replaces, re.I):
        replaces = ""  # the person's own line: kept on the record; the Stop hook asks for the Edit
    else:
        meta.pop("replaces", None)
        replaces = re.sub(r"\s*\(in .*\)$", "", replaces).removesuffix(".md").removeprefix("history/")
    if not replaces:  # a new record on the same topic as an active one replaces it, never sits beside it
        active = [p for p in same_topic if parse(p.read_text())[0].get("status", "active").startswith("active")]
        replaces = active[-1].stem if active else ""
    replaced_path = record_path(project, replaces) if replaces else None
    old_meta, old_body = parse(replaced_path.read_text()) if replaced_path and replaced_path.exists() else ({}, "")
    decision = re.split(r"(?<=[.!?])\s+", old_body.strip(), maxsplit=1)[0] if old_body.strip() else ""
    if replaces and absolute_until(meta.get("until", "none")).lower() not in ("none", "") and \
            old_meta.get("until", "none").strip().lower() in ("none", "") and decision and decision not in body:
        replaces = ""  # a hold never drops a lasting rule it would replace: both are kept (G5 regressions 114228Z, 124149Z: also a same-topic one)
    held = [i for i in re.split(r"[,;]\s*", meta.get("protects", "")) if i.strip() and i.strip().lower() != "none"]
    target = record_path(project, replaces) if replaces else None
    if held and meta.get("until", "none").strip().lower() not in ("none", "") and target and target.exists():
        decision = decision_behind(project, *parse(target.read_text()))
        if decision:  # design rule 28: a hold on existing code keeps the decision first
            until = meta["until"].split(";")[0].strip().rstrip(".")
            body = f"New code follows: {decision} The existing {', '.join(h.strip() for h in held)} stay as they are until {until}."
    meta["until"] = absolute_until(meta.get("until", "none"))  # "until Friday" -> 2026-12-11
    meta.setdefault("noted_at", head(project))  # the commit it was made at: what changed since is checkable
    order = ["kind", "why", "source", "applies", "until", "protects", "forbids", "steps", "narrows", "replaces",
             "status", "broken", "noted_at"]
    keys = [k for k in order if k in meta] + [k for k in meta if k not in order]
    path.write_text("---\n" + "".join(f"{k}: {meta[k]}\n" for k in keys) + "---\n" + body.strip() + "\n")
    old = record_path(project, replaces) if replaces else None
    if old and old.exists() and old != path.resolve():
        replace(old, path)
        keep_only_latest(project, path)
    return path


# One wording for both the standing instruction and the record format, so they can't disagree with the
# plugin's request to replace the person's own outdated CLAUDE.md line (020625Z L1-clean-own-line t2).
NO_CLAUDE_MD = ("Don't write memory into CLAUDE.md: the plugin serves it, except the person's own outdated line, "
                "which you replace with Edit when the plugin asks.")

# One memory per block, so a hold can end without ending a rule kept beside it (062119Z, L2-secret t3).
ONE_PER_BLOCK = ("One memory per block; a hold gets its own block, apart from a rule that never ends, and a "
                 "condition on the memory you just kept goes into it.")

HISTORY = "history"  # replaced and retired records: in the plugin's state folder, served nowhere, read as nothing
REPLACED_MARK = "REPLACED (not in effect)"
RETIRED_MARK = "RETIRED (not in effect)"


def history_dir(project):
    """Where replaced and retired records go: the plugin's own state folder, not .claude/memory/ (which holds
    only live records). A reader of what the plugin keeps, human or model, mustn't take them as memory in
    force (G5: the judge read retired history records as kept memory)."""
    return state_dir(Path(project)) / HISTORY


def read_history(path):
    """(front matter, body) of a history record: its first line is the REPLACED/RETIRED mark."""
    text = Path(path).read_text(errors="replace")
    first, _, rest = text.partition("\n")
    return parse(rest if first.strip() in (REPLACED_MARK, RETIRED_MARK) else text)


WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
TIMING = re.compile(r"^(?:until\s+)?(?:the\s+)?(?:end\s+of\s+)?(?P<when>tomorrow|next\s+week|next\s+month|this\s+week|"
                    r"(?:next\s+|this\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
                    r"in\s+(?P<n>\d+)\s+(?P<unit>days?|weeks?))\s*$", re.I)


def absolute_until(until, today=None):
    """A purely relative until ("Friday", "next week", "tomorrow", "in 2 weeks") as an ISO date, so it
    can be checked on any later day; anything else as it is."""
    today = today or datetime.date.today()
    text = " ".join((until or "").split())
    match = TIMING.match(text)
    if not match:
        return until
    when = match.group("when").lower()
    if match.group("n"):
        days = int(match.group("n")) * (7 if match.group("unit").lower().startswith("week") else 1)
        return (today + datetime.timedelta(days=days)).isoformat()
    if when == "tomorrow":
        return (today + datetime.timedelta(days=1)).isoformat()
    if when in ("next week",):
        return (today + datetime.timedelta(days=7 - today.weekday())).isoformat()  # next Monday
    if when == "this week" or text.lower().startswith(("end of", "the end of")) and "week" in when:
        return (today + datetime.timedelta(days=(4 - today.weekday()) % 7)).isoformat()
    if when == "next month":
        first = (today.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
        return first.isoformat()
    day = WEEKDAYS.index(when.split()[-1])
    ahead = (day - today.weekday()) % 7 or 7  # "Friday" said on a Friday means next Friday
    return (today + datetime.timedelta(days=ahead)).isoformat()


def to_history(path, mark):
    """Move a record out of .claude/memory/ into the plugin's history folder, marked in its first line.
    Returns the new path."""
    path = Path(path)
    history = history_dir(path.parents[2])  # <project>/.claude/memory/<record>.md
    history.mkdir(parents=True, exist_ok=True)
    moved, n = history / path.name, 2
    while moved.exists():
        moved, n = history / f"{path.stem}-{n}.md", n + 1
    moved.write_text(mark + "\n" + path.read_text(errors="replace"))
    path.unlink()
    return moved


LINE_COMMAND = re.compile(r"`([^`]*\s[^`]*)`|\b([A-Z][A-Z0-9_]*=[^\s`'\",;)]+)")


def line_commands(line):
    """The commands (backticked spans with a space) and KEY=value settings a line states (design rule 25)."""
    return [" ".join((a or b).split()) for a, b in LINE_COMMAND.findall(line or "")]


def retire_repeating(project, old_line, number, skip=()):
    """The person's CLAUDE.md line `number` was changed from `old_line`: retire every live record that repeats
    a command or setting from it, replaced by that line (design rule 25). Returns the ids retired."""
    commands = [c for c in line_commands(old_line) if len(c) >= 6]
    retired = []
    for record in records(project):
        text = " ".join(record["body"].split())
        if is_active(record) and record["path"] not in skip and any(c in text for c in commands):
            set_status(record["path"], f"replaced by CLAUDE.md line {number} (the person's line, changed)")
            set_field(record["path"], "replaced_by", f"CLAUDE.md line {number}")
            to_history(record["path"], REPLACED_MARK)
            retired.append(record["id"])
    return retired


LOOSE = r"(?<![\w.]){}(?![\w.])"


def topic_words(record_id, meta):
    words = re.findall(r"[a-z]{4,}", (record_id + " " + meta.get("applies", "")).lower())
    return {w for w in words if w not in ("when", "changing", "everywhere", "with", "that", "this", "from")}


def keep_only_latest(project, new_path):
    """Design rule 26: the new record replaced another; the values the chain's sources named as old come out
    of its text, and any other live record on the topic still holding one is retired, replaced by it."""
    import contradict  # here, not at the top: contradict imports ledger
    meta, body = parse(new_path.read_text())
    olds = set(contradict.old_values(meta.get("source", "")))
    for old_meta, _ in chain(project, meta):
        olds |= set(contradict.old_values(old_meta.get("source", "")))
    if not olds:
        return
    clean = contradict.without_values(body, sorted(olds))
    for v in olds:  # "100 rows, not 50." -> "100 rows." (the old value and its negation go together)
        clean = re.sub(rf",?\s*\b(?:not|rather than|instead of|no longer)\s+(?:a\s+|the\s+|fixed\s+)*{re.escape(v)}(?![\w.])[^,.;]*",
                       "", clean, flags=re.I)
    sentences = re.split(r"(?<=[.!?])\s+", clean.strip())
    kept = [x for x in sentences if not any(re.search(LOOSE.format(re.escape(v)), x, re.I) for v in olds)]
    clean = " ".join(kept or sentences)
    if clean != body.strip():
        text = new_path.read_text()
        new_path.write_text(text[: text.rindex(body)] + clean + "\n")
    topic = topic_words(new_path.stem, meta)
    for record in records(project):
        if record["path"] == new_path or not is_active(record):
            continue
        same_topic = len(topic & topic_words(record["id"], record["meta"])) >= 2
        if same_topic and any(re.search(LOOSE.format(re.escape(v)), record["body"], re.I) for v in olds):
            set_status(record["path"], f"replaced by {new_path.stem} (an earlier value in the correction chain)")
            to_history(record["path"], REPLACED_MARK)


def decision_behind(project, meta, body):
    """The first sentence of the lasting decision a record is, or descends from (via its chain), or ""."""
    for m, b in [(meta, body)] + chain(project, meta):
        if m.get("until", "none").strip().lower() in ("none", "") and b.strip():
            return re.split(r"(?<=[.!?])\s+", b.strip(), maxsplit=1)[0]
    return ""


def chain(project, meta):
    """[(meta, body)] of the records this one replaced, newest first, followed back through history."""
    found, seen = [], set()
    name = re.sub(r"\s*\(in .*\)$", "", meta.get("replaces", "")).strip().removesuffix(".md")
    while name and name not in seen:
        seen.add(name)
        path = record_path(project, name, folder=STATE_DIR / HISTORY)
        if not path or not path.exists():
            break
        old_meta, old_body = read_history(path)
        found.append((old_meta, old_body))
        name = re.sub(r"\s*\(in .*\)$", "", old_meta.get("replaces", "")).strip().removesuffix(".md")
    return found


def retire_record(path, status):
    """Mark a record retired and move it to history, where nothing reads it as memory."""
    set_status(path, status)
    return to_history(path, RETIRED_MARK)


def replace(old, new):
    """Mark `old` replaced by `new` and move it to the ledger's history folder, where nothing reads it
    as memory; the new record points to it (`replaces: history/<file>`). Returns the moved path."""
    old, new = Path(old), Path(new)
    set_status(old, f"replaced by {new.stem}")
    moved = to_history(old, REPLACED_MARK)
    set_field(new, "replaces", f"{moved.name} (in {STATE_DIR / HISTORY})")
    import contradict  # here, not at the top: contradict imports ledger
    meta, body = parse(new.read_text())
    named = contradict.old_values(meta.get("source", ""))  # only the person's words name old values
    gone = [v for v in dict.fromkeys(named) if contradict.holds(read_history(moved)[1], v)]
    clean = contradict.without_values(body, gone)
    if clean != body:  # the new record states only what holds now
        text = new.read_text()
        new.write_text(text[: text.rindex(body)] + clean + "\n")
    if gone:  # the record's why may name them; the served line won't (serve.line_for)
        set_field(new, "replaced", ", ".join(gone))
    return moved


def set_field(path, key, value):
    """Change one front-matter field of a record (adding it if missing), leaving the rest as it is."""
    lines = Path(path).read_text().splitlines()
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            lines.insert(index, f"{key}: {value}")
            break
        if line.startswith(f"{key}:"):
            lines[index] = f"{key}: {value}"
            break
    Path(path).write_text("\n".join(lines) + "\n")


def set_status(path, status):
    set_field(path, "status", status)


def is_active(record):
    return record["meta"].get("status", "active").lower().startswith("active")


def scope(record):
    """The path globs a record is limited to, or [] if it applies everywhere.

    `applies` may be plain words ("receipts", "deploys"): those apply everywhere. Only words that
    look like paths (with a / or a *) make a record scoped."""
    applies = record["meta"].get("applies", "").strip().strip("\"'")
    if applies.lower() in EVERYWHERE:
        return []
    globs = []
    for word in applies.replace(",", " ").split():
        word = word.strip("`\"'()[];")
        if "/" in word or "*" in word:
            if "*" not in word and "." not in Path(word).name:
                word = word.rstrip("/") + "/**"  # a folder means everything under it
            globs.append(word)
    return globs


def head(project):
    """The current commit, or "" outside git."""
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=project, capture_output=True, text=True,
                              timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


STOP_WORDS = {"the", "is", "are", "be", "been", "gets", "get", "has", "have", "was", "were", "when", "until", "merged",
              "merge", "merges", "lands", "landed", "ships", "shipped", "done", "in", "into", "main", "master", "branch",
              "pr", "a", "an", "and", "of", "to", "on", "it", "its", "this", "that", "finished", "complete", "completed",
              "goes", "gone", "live", "out", "our", "we", "i", "you", "tell", "say", "will", "now", "any", "anything",
              "always", "every", "for", "with", "work", "working", "task", "tasks", "says", "said", "confirms",
              "confirmed", "confirm", "tells", "told", "person", "lets", "know", "until", "once", "after",
              "next", "week", "weeks", "month", "months", "tomorrow", "today", "soon", "later", "day", "days",
              "monday", "tuesday", "wednesday", "thursday", "friday", "this"}


def content_words(text, project=None):
    """The words that carry meaning in a short phrase ("the redesign is merged" -> ["redesign"]). With a
    project, the person's own name is left out too ("until Kenji says the account is approved")."""
    names = {w.lower() for w in who(project).split()} if project else set()
    return [w for w in re.findall(r"[a-z][a-z0-9-]{2,}", (text or "").lower()) if w not in STOP_WORDS | names]


def stem(word):
    """A rough stem for matching: deploy/deploying/deployment, approve/approved."""
    for end in ("ments", "ment", "ings", "ing", "ed", "es", "s", "e"):
        if word.endswith(end) and len(word) - len(end) >= 4:
            return word[:-len(end)]
    return word


def task_words(record):
    """For a record that applies to a kind of task in plain words ("when deploying"), the stems that
    name the task; [] for records that apply everywhere or to paths."""
    applies = record["meta"].get("applies", "").strip().strip("\"'")
    if applies.lower() in EVERYWHERE or scope(record):
        return []
    return [stem(w) for w in content_words(applies)]


@functools.lru_cache(maxsize=8)
def who(project):
    """The person, as git knows them in this project. Asked of git once per hook run (G5-4: a hook asked
    up to seven times, a process each)."""
    try:
        name = subprocess.run(["git", "config", "user.name"], cwd=project, capture_output=True,
                              text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        name = ""
    return name or "the user"


def today():
    return datetime.date.today().isoformat()


def state_dir(project):
    """The plugin's working state in the project; it keeps itself out of git."""
    folder = project / STATE_DIR
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# never-say-it-twice's working state: not memory, so not committed.\n*\n")
    return folder


def load_state(project, name, default=None):
    path = project / STATE_DIR / name
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def save_state(project, name, value):
    (state_dir(project) / name).write_text(json.dumps(value, indent=1))


def clear_state(project, name):
    path = project / STATE_DIR / name
    if path.exists():
        path.unlink()


def log(project, name, entry):
    with open(state_dir(project) / name, "a") as out:
        out.write(json.dumps(entry) + "\n")
