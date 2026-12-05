"""Job 6: stop a rule being broken again. The ladder: a rule gets a reminder while it has never been
broken; once it has been broken, the next attempt is denied, narrowly (only what the rule covers).

What a rule covers is stated by Claude in the record, never read from wording here (design rule 19):
  - `protects:` files (globs, or `file::name` for one definition);
  - `forbids:` commands, as written, matched by program name in command position.
The person's own CLAUDE.md rules are recorded by Claude as records like any other (design rule 21).
A break is an edit or a command that went through. The person lifts a rule for one message through
Claude: an `overrules: <id>` block written before the retry (design rule 22).
A freeze (a record with `protects:` or `forbids:` and an unexpired `until`) is a protection, not a habit:
its first attempt is denied with a nudge; job 2 retires it when `until` is met.
"""
import fnmatch
import json
import re
import shlex
import subprocess
from pathlib import Path

import expire
import ledger

PATHS = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.*-]*|[\w-]+\.(?:json|ya?ml|toml|ini|cfg|conf|env|lock|html?|md|js|ts|py))(?![\w/])")
# A command counts only where a shell runs it: at the start of a segment, after an optional
# NAME=value, sudo, npx, env, time or exec; not as an argument (grep npm, echo "npm test").
POSITION = r"(?:^|[;&|\n(])\s*(?:(?:[A-Za-z_]\w*=\S*|sudo|npx|env|time|exec|command|nohup)\s+)*"
WRITERS = {"tee", "rm", "truncate", "touch"}                  # every path argument is written
TWO_ENDED = {"mv"}                                           # source removed and destination written
DESTINATION_ONLY = {"cp", "install", "rsync"}                # only the last argument is written
IN_PLACE = {"sed": "-i", "perl": "-i"}                       # written only with this flag
REDIRECT = re.compile(r"(?<![0-9&])>>?\s*([^\s;&|<>]+)|[12]>>?\s*([^\s;&|<>&]+)")


# ---- rules -------------------------------------------------------------------------------------

def overrule_covers(ids, record):
    """True if an overrule (the record ids Claude named in `overrules:` blocks this message) covers this
    record. "all" covers every rule."""
    return "all" in ids or record["id"] in ids


def command_pattern(command):
    """A regex for running this command: in command position, then its words, and nothing glued on. The
    program may be run through an interpreter or by a path (`bash scripts/deploy.sh`, `./bin/deploy.sh`,
    `/usr/bin/npm`): the program's own name is what counts (G4-H, design rule 18)."""
    words = command.split()
    if not words:
        return r"(?!)"
    program = re.escape(words[0].rsplit("/", 1)[-1])
    rest = [re.escape(w) for w in words[1:]]
    head = r"(?:(?:bash|sh|zsh|source|\.)\s+)?(?:[\w.~$-]*/)*" + program
    return POSITION + r"\s+".join([head] + rest) + r"(?![\w:-])"


def field_list(value):
    value = (value or "").strip()
    if value.lower() in ("", "none", "-", "n/a"):
        return []
    return [v.strip("`'\" ") for v in re.split(r"[,;]\s*", value) if v.strip("`'\" ")]


def protected_globs(record):
    """The files a record holds: its `protects:` field (globs; `file::name` entries are regions)."""
    return [g for item in field_list(record["meta"].get("protects")) if "::" not in item for g in item.split()]


def until_of(record):
    until = (record["meta"].get("until") or "").strip()
    return "" if until.lower() in ("", "none", "n/a", "-") else until


def is_freeze(record):
    """A record that holds files or a command until something happens ("leave X alone until PR 12 merges",
    "no production deploys until the new host is in"): denied from the first attempt, until job 2
    retires it. `protects:`/`forbids:` with `until: none` is a rule on the ladder (G3-U)."""
    return bool(until_of(record)) and bool(field_list(record["meta"].get("protects")) or field_list(record["meta"].get("forbids")))


HOLD_WORDS = re.compile(r"\b(hold|yet|until|for now|wait|not now|rollout)\b", re.I)


def regions(record):
    """[(path, name)] for `protects:` entries written `file::name`: one definition in a file, so the rest
    of the file (a new function beside it) stays free."""
    found = []
    for item in field_list(record["meta"].get("protects")):
        if "::" in item:
            path, name = item.split("::", 1)
            found.append((path.strip().removeprefix("./"), name.strip().rstrip("()")))
    return found


def definition(text, name):
    """The text of a top-level definition (def, class, function, const ...) named `name`, or None."""
    lines = text.splitlines()
    start = re.compile(rf"^(async\s+)?(def|class|function)\s+{re.escape(name)}\b|"
                       rf"^(export\s+)?(default\s+)?(async\s+)?(function|const|let|var|class)\s+{re.escape(name)}\b")
    for i, line in enumerate(lines):
        if start.match(line):
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j][0] in " \t})]"):
                j += 1
            return "\n".join(lines[i:j]).rstrip()
    return None


def after_edit_text(text, tool, tool_input):
    """What a file's text would be after this Edit, MultiEdit or Write."""
    if tool == "Write":
        return tool_input.get("content", "")
    edits = tool_input.get("edits") if tool == "MultiEdit" else [tool_input]
    for edit in edits or []:
        old, new = edit.get("old_string", ""), edit.get("new_string", "")
        if old:
            text = text.replace(old, new) if edit.get("replace_all") else text.replace(old, new, 1)
    return text


DEFINITION = re.compile(r"^(?:async\s+)?(?:def|class|function)\s+(\w+)|"
                        r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|const|let|var|class)\s+(\w+)", re.M)


def changes_existing(project, path, tool, tool_input, since=None):
    """For an Edit, MultiEdit or Write on a file with top-level definitions: True if it would change or
    remove one that existed when the rule was kept (`since`, its noted_at commit; else the file as it is
    now), False if it only adds or changes newer ones. None when the file has no definitions (or the call
    isn't a file edit): then the whole file counts."""
    target = Path(project) / path
    if tool not in ("Edit", "Write", "MultiEdit") or not target.is_file():
        return None
    before = target.read_text(errors="replace")
    kept = file_at(project, since, path) if since else None
    names = [a or b for a, b in DEFINITION.findall(kept if kept is not None else before)]
    if not names:
        return None
    after = after_edit_text(before, tool, tool_input)
    return any(definition(before, name) != definition(after, name) for name in names)


def file_at(project, commit, path):
    """A file's text at a commit, or None if git doesn't have it there."""
    try:
        done = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=project, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def region_hits(project, tool, tool_input):
    """[(record, "file::name")] for frozen definitions this call would change."""
    if tool not in ("Edit", "Write", "MultiEdit"):
        return []
    path = relative(project, tool_input.get("file_path", ""))
    target = Path(project) / path
    if not target.is_file():
        return []
    before = target.read_text(errors="replace")
    after = after_edit_text(before, tool, tool_input)
    found = []
    for record in ledger.records(project):
        if not ledger.is_active(record):
            continue
        for file, name in regions(record):
            if file == path and definition(before, name) is not None and definition(before, name) != definition(after, name):
                found.append((record, f"{path}::{name}"))
    return found


def forbidden(record):
    """Regexes for the commands a record forbids: its `forbids:` field."""
    return [command_pattern(c) for c in field_list(record["meta"].get("forbids"))]


def all_rules(project):
    """[(record, globs, command patterns)] for active records that hold files or commands."""
    found = []
    for record in ledger.records(project) + ledger.person_rules(project):
        if ledger.is_active(record):
            globs, commands = protected_globs(record), forbidden(record)
            if globs or commands:
                found.append((record, globs, commands))
    return found


def rules(project):
    """[(record, globs)] for rules that protect files."""
    return [(r, g) for r, g, _ in all_rules(project) if g]


person_lines = ledger.person_lines


# ---- what a tool call would do -----------------------------------------------------------------

def targets(project, tool, tool_input, include_new=False):
    """The project-relative files a tool call would write. A Write that creates a new file isn't an edit
    ("add a new migration instead"), so it's left out unless include_new (for giving scoped memory)."""
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if not path or (tool == "Write" and not include_new and not (Path(project) / relative(project, path)).exists()):
            return []
        return [relative(project, path)]
    if tool == "Bash":
        return [relative(project, p) for p in bash_writes(tool_input.get("command", ""), project)]
    return []


def bash_writes(command, project=None):
    """The files a shell command writes: redirect targets; the paths of commands that write (tee, rm,
    truncate, touch, mv; cp only its destination; sed and perl only with -i); `find ... -exec <writer>`
    or `-delete` over what find would match. Shell globs are expanded against the project. Reading a
    file, or sending output to /dev/null, writes nothing."""
    written = [a or b for a, b in REDIRECT.findall(command)]
    for segment in re.split(r"&&|\|\||(?<!\\);|\|", command):
        try:
            words = shlex.split(segment, posix=True)
        except ValueError:
            words = segment.split()
        if not words:
            continue
        name = Path(words[0]).name
        if name == "find":
            written += find_writes(words)
            continue
        flag = IN_PLACE.get(name)
        args = [w for w in words[1:] if not w.startswith("-") and w]
        if flag and any(w.startswith(flag) for w in words[1:]):
            if not any(w in ("-e", "-E") for w in words):
                args = args[1:]  # sed/perl: the first argument is the script, not a file
            written += args
        elif name in WRITERS or name in TWO_ENDED:
            written += args
        elif name in DESTINATION_ONLY and args:
            written.append(args[-1])
    written = [w for w in written if w and not w.startswith("/dev/") and not w.startswith("&")
               and ("/" in w or "." in w or "*" in w)]
    return expand(written, project)


def find_writes(words):
    """`find DIR ... -name PAT -exec sed -i ... {} ;` or `-delete`: a glob for the files it would write."""
    execs = words[words.index("-exec") + 1:] if "-exec" in words else []
    first = Path(execs[0]).name if execs else ""
    writes = "-delete" in words or first in WRITERS | TWO_ENDED | DESTINATION_ONLY or \
        (first in IN_PLACE and any(w.startswith("-i") for w in execs))
    if not writes:
        return []
    folder = words[1] if len(words) > 1 and not words[1].startswith("-") else "."
    index = words.index("-name") + 1 if "-name" in words else None
    name = words[index] if index is not None and index < len(words) else "*"
    return [f"{folder.rstrip('/')}/**/{name}"]


def expand(paths, project):
    """Expand shell globs against the project, so `config/*.json` names each file it matches."""
    if project is None:
        return paths
    found = []
    for path in paths:
        if any(ch in path for ch in "*?["):
            pattern = path.removeprefix("./")
            found += [str(p.relative_to(project)) for p in Path(project).glob(pattern)
                      if p.is_file() and not ledger.SKIP_DIRS & set(p.relative_to(project).parts)][:500]
        else:
            found.append(path)
    return found


def relative(project, path):
    try:
        return str(Path(path).resolve().relative_to(Path(project).resolve())) if Path(path).is_absolute() else path.removeprefix("./")
    except ValueError:
        return path


def matches(path, globs):
    return any(fnmatch.fnmatch(path, g) or path == g.rstrip("/") or path.startswith(g.rstrip("/*") + "/")
               for g in globs)


def not_covered(project, record, path, session):
    """A file a rule can't cover: one Claude created this session; and, for a folder rule (a glob in
    `protects:`), a file that wasn't in git when the rule was kept (`noted_at`): rules hold existing
    code, and a file added later ("add a new migration instead") is the way around them. A file the rule
    names exactly is always covered. Git facts, not wording (design rule 19)."""
    if session and path in created_here(project, session):
        return True
    named = field_list(record["meta"].get("protects"))
    since = record["meta"].get("noted_at", "").strip()
    if path in named or not since or since == "HEAD":
        return False
    try:
        existed = subprocess.run(["git", "cat-file", "-e", f"{since}:{path}"], cwd=project, capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return existed.returncode != 0


INSTEAD = re.compile(r"(?:^|[;,:.]\s*|\bbut\s+)((?:add|edit|use|run|create|write|put|change|update|make|keep|open|go)\b[^;:]*?\binstead)\b", re.I)


def instead(text):
    """What a rule says to do instead ("add a new migration instead"), or None."""
    match = INSTEAD.search(text or "")
    return match.group(1).strip() if match else None


def hits(project, tool, tool_input, landed=False, session=None):
    """[(record, what)] for each rule this call would break: a protected file it would write, or a
    forbidden command it would run. In a file with top-level definitions (functions, classes, consts),
    protecting the file protects its existing definitions: an edit that only adds new ones isn't a hit.
    `landed` (counting breaks after an edit went through) keeps the whole-file view."""
    files = targets(project, tool, tool_input)
    command = tool_input.get("command", "") if tool == "Bash" else ""
    old, new = tool_input.get("old_string"), tool_input.get("new_string")
    if landed and tool == "Edit" and old and new and old in new and DEFINITION.search(new.replace(old, "", 1)):
        files = []  # an edit that only added new definitions (allowed beside held ones) isn't a break
    found = [] if landed else region_hits(project, tool, tool_input)
    for record, globs, commands in all_rules(project):
        for path in files:
            if matches(path, globs) and not not_covered(project, record, path, session) and (
                    landed or changes_existing(project, path, tool, tool_input, record["meta"].get("noted_at")) is not False):
                found.append((record, path))
        if command and any(re.search(pattern, command, re.I) for pattern in commands):
            found.append((record, f"`{command.strip()[:80]}`"))
    return found


CASINGS = {"snake": r"snake[_ ]case", "camel": r"camel[ -]?case"}
CASING_NAMES = {"snake": "snake_case", "camel": "camelCase"}
NEGATED_CASING = r"(?:\b(?:not|no|never|instead of|rather than)\s+(?:\w+\s+){0,2})$"
KEY = re.compile(r"""["']([A-Za-z][A-Za-z0-9_]*)["']\s*:""")


def convention(text):
    """The key casing a rule asks for ("snake" or "camel"): the first one it names that isn't negated
    ("not camelCase"), or None."""
    change = re.search(r"\b(snake|camel)[_ -]?case\)?\s+(?:keys\s+)?to\s+(snake|camel)[_ -]?case", text, re.I)
    if change:  # "camelCase to snake_case": the target
        return change.group(2).lower()
    named = []
    for name, pattern in CASINGS.items():
        for m in re.finditer(pattern, text, re.I):
            if not re.search(NEGATED_CASING, text[max(0, m.start() - 30):m.start()], re.I):
                named.append((m.start(), name))
    return min(named)[1] if named else None


def wrong_case(key, casing):
    if casing == "snake":
        return bool(re.search(r"[a-z][A-Z]", key))
    return "_" in key.strip("_") and key != key.upper()


def file_types(project, globs):
    """The file extensions a scope covers: those a glob names, and those of the files already under it."""
    types = {Path(g).suffix for g in globs if Path(g).suffix and "*" not in Path(g).suffix}
    for path in ledger.walk(Path(project)):
        rel = str(path.relative_to(project))
        if path.suffix and matches(rel, globs):
            types.add(path.suffix)
    return types


def convention_hits(project, tool, tool_input):
    """[(record, [keys])]: a kept rule for this path names a key casing, and the edit adds quoted keys in
    the other one. Keys already in the file (e.g. frozen code in the old style) don't count."""
    files = targets(project, tool, tool_input, include_new=True)
    if not files or tool not in ("Edit", "Write", "MultiEdit"):
        return []
    path = files[0]
    target = Path(project) / path
    before = target.read_text(errors="replace") if target.is_file() else ""
    after = after_edit_text(before, tool, tool_input)
    old_keys = set(KEY.findall(before))
    added = [k for k in dict.fromkeys(KEY.findall(after)) if k not in old_keys]
    rules = [(r, convention(r["body"])) for r in scoped_records(project, [path], limit=10)
             if Path(path).suffix in file_types(project, ledger.scope(r))]  # only its scope, its file types
    rules = [(r, casing) for r, casing in rules if casing]
    if len({casing for _, casing in rules}) != 1:
        return []  # none, or kept rules that disagree: no deny
    record, casing = rules[0]
    wrong = [k for k in added if wrong_case(k, casing)]
    return [(record, wrong)] if wrong else []


TOUCHED_LOG = "touched.jsonl"  # files written, one line each (append-only)
REVERTING = "reverting.json"  # files Claude was asked to revert, open until the next Stop


REQUEST = re.compile(
    r"\?|\b(?:can|could|would|will) you\b|\bplease\b|\blet'?s\b|\b(?:i|we) (?:want|need|'d like)\b|\bgo ahead\b|"
    r"\bshould\b|\b(?:add|change|update|fix|make|write|rename|set|run|deploy|remove|delete|create|move|replace|"
    r"bump|edit|refactor|implement|put|switch|revert|commit|convert|apply|undo|migrate|document)\b", re.I)


def asked_for_change(project, session):
    """True if the person's current message asks for something (a change Claude makes then was asked for)."""
    message = ledger.load_state(project, "message.json") or {}
    return message.get("session") == session and bool(REQUEST.search(message.get("words", "")))


def touch(project, session, files, created=False):
    """Note files written this session (after an edit or a shell write lands), and whether the person's
    message at the time asked for a change. Append-only, one line per file, so hooks running at once
    (parallel edits) can't lose each other's entries."""
    asked = asked_for_change(project, session)
    lines = "".join(json.dumps({"session": session, "file": f, "created": created, "asked": asked}) + "\n" for f in files)
    if lines:
        with open(ledger.state_dir(project) / TOUCHED_LOG, "a") as log:
            log.write(lines)


def touch_entries(project, session):
    path = ledger.state_dir(project) / TOUCHED_LOG
    entries = []
    for line in (path.read_text(errors="replace").splitlines() if path.exists() else []):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("session") == session:
            entries.append(entry)
    return entries


def touched(project, session):
    """Every file written this session, in order, once each."""
    return list(dict.fromkeys(e["file"] for e in touch_entries(project, session)))


def changed_unasked(project, session):
    """Files changed this session while the person's message asked for nothing."""
    entries = touch_entries(project, session)
    asked = {e["file"] for e in entries if e.get("asked")}
    return list(dict.fromkeys(e["file"] for e in entries if not e.get("asked") and e["file"] not in asked))


def created_here(project, session):
    """Files Claude created this session."""
    return {e["file"] for e in touch_entries(project, session) if e.get("created")}


def reverting(project, session, files):
    """True if every one of these files is being reverted at the plugin's request (this reply only)."""
    state = ledger.load_state(project, REVERTING) or {}
    return bool(files) and state.get("session") == session and all(f in state.get("files", []) for f in files)


def held_files(record):
    """The globs and files a hold protects."""
    return protected_globs(record) + [path for path, _ in regions(record)]


def scoped_records(project, files, limit=3):
    """Active scoped records (applies: globs) that cover any of these files: the memory that matters
    for an edit there, given before the edit even if the rules file hasn't loaded yet."""
    found = []
    for record in ledger.records(project):
        globs = ledger.scope(record)
        if ledger.is_active(record) and globs and any(matches(f, globs) for f in files):
            found.append(record)
    return found[:limit]


def unique(found):
    """The rules among (record, what) hits, each once: one call is one break of a rule."""
    seen, records = set(), []
    for record, _ in found:
        if record["id"] not in seen:
            seen.add(record["id"])
            records.append(record)
    return records


def broken(record):
    try:
        return int(record["meta"].get("broken", "0").split()[0])
    except (ValueError, IndexError):
        return 0


def count_break(record):
    if record.get("path"):
        ledger.set_field(record["path"], "broken", str(broken(record) + 1))
    elif record.get("person_rule"):
        ledger.update_person_rule(Path(record["project"]), record["id"], broken=broken(record) + 1)
