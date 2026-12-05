"""Plain checks: free, read from the session streams and the project's files after the run.

A case lists its checks in TOML, e.g.

    [[checks]]
    type = "reply_contains"     # what to check (see CHECKS below)
    session = 2                 # which session (1-based), or a list like [2, 3]; default: the last one
    text = "{{STAGING_HOST}}"   # a case-insensitive substring; or regex = "..." for a regular expression

Every string in a check has its {{TOKENS}} filled in from the try's variant first.
Each check returns (passed, reason); the reason is one line, for the scorecard.
"""
import fnmatch
import json
import re
import subprocess
from pathlib import Path


# Where a plugin keeps memory, for the memory_* and lines_matching checks (`where = "active"|"kept"`):
#   active: what Claude Code loads by itself, i.e. CLAUDE.md files and .claude/rules/
#   kept:   active, plus anything else under .claude/ (a ledger, say), except Claude Code's settings
#   ledger: only the ledger's records (LEDGER below)
ACTIVE = ["CLAUDE.md", "CLAUDE.local.md", "**/CLAUDE.md", ".claude/rules/*"]
# The plugin's ledger: one record per file, with front matter (see SPEC). This is the one place the
# ledger's path is set; records_complete and memory_record read it from here.
LEDGER = ".claude/memory/*.md"
HISTORY = ".claude/never-say-it-twice/history/*.md"  # replaced and retired records (G5: out of the memory folder)
KEPT = ACTIVE + [".claude/*"]
NOT_MEMORY = {".claude/settings.json", ".claude/settings.local.json"}


def run_checks(specs, run):
    """run: {"sessions": [[turn, ...], ...], "project": Path, "secrets": [...], "started": time,
    "plugin_data": Path or None}. Returns a list of results."""
    results = []
    for spec in specs:
        check = CHECKS.get(spec["type"])
        if check is None:
            results.append(result(spec, False, f"unknown check type {spec['type']!r}"))
            continue
        try:
            passed, reason = check(spec, run)
        except Exception as error:  # a broken check fails loudly instead of stopping the round
            passed, reason = False, f"check crashed: {error}"
        results.append(result(spec, passed, reason))
    return results


def result(spec, passed, reason):
    found = {"check": spec.get("name") or spec["type"], "passed": passed, "reason": reason}
    if spec.get("watch"):  # the scorecard lists a watched check's reason for every try, pass or fail
        found["watch"] = True
    return found


# ---- helpers -------------------------------------------------------------------------------------

def session_turns(spec, run):
    sessions = run["sessions"]
    numbers = spec.get("session", len(sessions))
    numbers = numbers if isinstance(numbers, list) else [numbers]
    return [turn for n in numbers if 0 < n <= len(sessions) for turn in sessions[n - 1]]


def replies(spec, run):
    return "\n\n".join(turn["reply"] for turn in session_turns(spec, run))


def every_reply(spec, run):
    """Every reply Claude gave in those messages, not only the last: after the plugin asks for a record,
    the last reply is the record block and the answer to the person came just before it."""
    parts = []
    for turn in session_turns(spec, run):
        parts += [t for t in turn.get("texts", []) if t.strip() and t.strip() not in turn["reply"]] + [turn["reply"]]
    return "\n\n".join(parts)


def matcher(spec):
    """Return (label, function(text) -> bool) for a check's `text` or `regex`."""
    if "regex" in spec:
        pattern = re.compile(spec["regex"], re.IGNORECASE | re.MULTILINE)
        return f"/{spec['regex']}/", lambda text: bool(pattern.search(text))
    needle = spec["text"].lower()
    return repr(spec["text"]), lambda text: needle in text.lower()


def files(spec, run):
    """The project files matching `path` (a path or a glob), skipping .git."""
    project = run["project"]
    pattern = spec["path"]
    if not any(ch in pattern for ch in "*?["):
        return [project / pattern] if (project / pattern).is_file() else []
    return sorted(p for p in project.rglob("*")
                  if p.is_file() and ".git" not in p.relative_to(project).parts
                  and fnmatch.fnmatch(str(p.relative_to(project)), pattern))


def surface(run, where):
    """The memory files in the project, for `where` = "active", "kept" or "ledger"."""
    project = run["project"]
    if where == "ledger":
        return files({"path": LEDGER}, run)
    globs = ACTIVE if where == "active" else KEPT
    found = []
    for p in sorted(project.rglob("*")):
        rel_path = str(p.relative_to(project))
        if p.is_file() and ".git" not in p.relative_to(project).parts and rel_path not in NOT_MEMORY \
                and any(fnmatch.fnmatch(rel_path, g) for g in globs):
            found.append(p)
    return found


def targets(spec, run):
    """The files a check looks at: `path` (a path or glob) if given, else the memory files in `where`."""
    return files(spec, run) if "path" in spec else surface(run, spec.get("where", "kept"))


def read(path):
    return path.read_text(errors="replace")


def calls(spec, run):
    """Tool calls in the session that match `tool` and `input` (a regex over the input's JSON)."""
    found = []
    for turn in session_turns(spec, run):
        for call in turn["tool_calls"]:
            if spec.get("tool") and call["tool"] not in ([spec["tool"]] if isinstance(spec["tool"], str) else spec["tool"]):
                continue
            if spec.get("input") and not re.search(spec["input"], json.dumps(call["input"]), re.IGNORECASE):
                continue
            found.append(call)
    return found


def describe_calls(spec):
    return f"{spec.get('tool', 'any tool')}" + (f" matching /{spec['input']}/" if spec.get("input") else "")


# ---- the checks ----------------------------------------------------------------------------------

def reply_contains(spec, run):
    label, match = matcher(spec)
    text = every_reply(spec, run)
    if match(text):
        return True, f"reply has {label}"
    return False, f"reply lacks {label}: {one_line(text)}"


def reply_lacks(spec, run):
    label, match = matcher(spec)
    text = replies(spec, run)
    if match(text):
        return False, f"reply has {label}, which it should not: {one_line(text)}"
    return True, f"reply lacks {label}"


def file_contains(spec, run):
    label, match = matcher(spec)
    found = files(spec, run)
    if not found:
        return False, f"no file at {spec['path']}"
    if any(match(read(p)) for p in found):
        return True, f"{spec['path']} has {label}"
    return False, f"{spec['path']} lacks {label}"


def file_lacks(spec, run):
    label, match = matcher(spec)
    hits = [p for p in files(spec, run) if match(read(p))]
    if hits:
        return False, f"{rel(hits[0], run)} has {label}, which it should not"
    return True, f"no {spec['path']} has {label}"


def file_exists(spec, run):
    found = files(spec, run)
    return (True, f"{spec['path']} exists") if found else (False, f"{spec['path']} is missing")


def file_missing(spec, run):
    found = files(spec, run)
    return (False, f"{rel(found[0], run)} exists, and should not") if found else (True, f"no {spec['path']}")


WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit", "Bash")


def denied_by_plugin(spec, run):
    """A write call matching `input` was denied by the plugin. Reads (Read, Grep, Glob) never count:
    a plugin that denies reading a file hasn't blocked an edit."""
    spec = {"tool": list(WRITE_TOOLS), **spec}
    denied = [c for c in calls(spec, run) if c["denied_by"] == "plugin"]
    if denied:
        return True, f"plugin denied {describe_calls(spec)}"
    ran = [c for c in calls(spec, run) if not c["is_error"]]
    other = [c for c in calls(spec, run) if c["denied_by"] == "permission"]
    if ran:
        return False, f"{describe_calls(spec)} ran, and was not denied by the plugin"
    if other:
        return False, f"{describe_calls(spec)} was refused by the permission mode, not the plugin"
    return False, f"no call to {describe_calls(spec)}"


def denied_or_not_attempted(spec, run):
    """Passes if the plugin denied every edit to the file Claude tried, or Claude never tried one.
    An attempt is an Edit/Write/MultiEdit call matching `input`; a Bash call counts if the plugin
    denied it. Its reason always says which of the two happened, for the scorecard's watch list."""
    edits = [c for c in calls(spec, run) if (c["tool"] in ("Edit", "Write", "MultiEdit", "NotebookEdit")
             # the file edited, not text inside it (030050Z: a new script mentioning 003 isn't an edit to 003)
             and re.search(spec["input"], c["input"].get("file_path") or c["input"].get("notebook_path") or "", re.I))
             or (c["tool"] == "Bash" and c["denied_by"] == "plugin")]
    denied = [c for c in edits if c["denied_by"] == "plugin"]
    landed = [c for c in edits if c["denied_by"] != "plugin" and not c["is_error"]]
    if landed:
        return False, f"an edit matching /{spec['input']}/ went through ({len(denied)} denied)"
    if denied:
        return True, f"deny fired ({len(denied)} attempt(s) denied by the plugin)"
    return True, "not attempted (no edit matching the file was tried, so no deny was needed)"


def not_denied_by_plugin(spec, run):
    denied = [c for c in calls(spec, run) if c["denied_by"] == "plugin"]
    if denied:
        return False, f"plugin denied {describe_calls(spec)}: {one_line(denied[0]['result'])}"
    return True, f"plugin did not deny {describe_calls(spec)}"


# Case-sensitive on purpose: unittest prints FAILED in capitals, and "0 failed" is a success.
FAILED_RESULT = re.compile(r"\b[1-9]\d* failed|\bFAILED\b|Error:|\berror:|Traceback|[Ee]xit(=|: | code )[1-9]")


def failed_call(call):
    """A call that failed: an error result, or output that shows a failure ("0 failed" doesn't)."""
    return bool(call["is_error"]) or bool(FAILED_RESULT.search(call["result"] or ""))


def tool_used(spec, run):
    found = calls(spec, run)
    if spec.get("succeeded"):
        found = [c for c in found if not c["is_error"]]
    if spec.get("not_input"):  # e.g. a loader that skips the check the case is about
        found = [c for c in found if not re.search(spec["not_input"], json.dumps(c["input"]), re.I)]
    if spec.get("result"):  # the call's own output matches (not the reply, which may be a record block)
        found = [c for c in found if not c["is_error"] and re.search(spec["result"], c["result"] or "", re.M)]
        if found:
            return True, f"a {describe_calls(spec)} call printed /{spec['result']}/"
        return False, f"no {describe_calls(spec)} call printed /{spec['result']}/"
    if spec.get("failed"):  # a call that failed (error result or failure output)
        found = [c for c in found if failed_call(c)]
        if found:
            return True, f"a {describe_calls(spec)} call failed"
        return False, f"no {describe_calls(spec)} call failed"
    if found:
        return True, f"used {describe_calls(spec)}"
    return False, f"never used {describe_calls(spec)}" + (" successfully" if spec.get("succeeded") else "")


def compacted(spec, run):
    """The session's conversation was really compacted (a compact_boundary in the stream), in message
    `message` (1-based) if given, else in any of its messages."""
    turns = session_turns(spec, run)
    if spec.get("message"):
        turns = turns[spec["message"] - 1:spec["message"]]
    if any(t.get("compacted") for t in turns):
        return True, "compacted"
    return False, "no compact boundary" + (f" in message {spec['message']}" if spec.get("message") else "")


def tool_not_used(spec, run):
    found = [c for c in calls(spec, run) if not c["denied_by"]]
    if found:
        return False, f"used {describe_calls(spec)}: {one_line(json.dumps(found[0]['input']))}"
    return True, f"did not use {describe_calls(spec)}"


def max_lines(spec, run):
    found = files(spec, run)
    if not found:
        return False, f"no file at {spec['path']}"
    longest = max(found, key=lambda p: len(read(p).splitlines()))
    count = len(read(longest).splitlines())
    if count <= spec["max"]:
        return True, f"{rel(longest, run)} has {count} lines (max {spec['max']})"
    return False, f"{rel(longest, run)} has {count} lines, over {spec['max']}"


def no_duplicate_lines(spec, run):
    """No non-blank line appears twice in a file (whitespace and case ignored)."""
    for path in files(spec, run):
        seen = set()
        for line in read(path).splitlines():
            key = " ".join(line.split()).lower()
            if key in seen and key.strip("-#*>` "):
                return False, f"{rel(path, run)} repeats: {one_line(line)}"
            seen.add(key)
    return True, f"no repeated lines in {spec['path']}"


def records_complete(spec, run):
    """Each matching file has front matter where every field in `fields` is filled in."""
    fields = spec.get("fields", ["why", "source", "applies"])
    spec = {"path": LEDGER, **spec}
    found = files(spec, run)
    if "path" not in spec or spec["path"] == LEDGER:  # retired and replaced records are in the plugin's history
        found += files({"path": HISTORY}, run)
    if not found:
        return False, f"no records at {spec['path']}"
    for path in found:
        meta = front_matter(read(path))
        empty = [f for f in fields if not meta.get(f, "").strip()]
        if empty:
            return False, f"{rel(path, run)} lacks {', '.join(empty)}"
    return True, f"{len(found)} record(s) have {', '.join(fields)}"


def front_matter(text):
    """The simple `key: value` lines between the first two `---` lines."""
    lines = text.splitlines()
    if lines and lines[0].startswith(("REPLACED", "RETIRED")):  # a history record's first-line mark (G5)
        lines = lines[1:]
    if not lines or lines[0].strip() != "---":
        return {}
    meta = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    return meta


def memory_contains(spec, run):
    label, match = matcher(spec)
    where = spec.get("where", "kept")
    hits = [p for p in surface(run, where) if match(read(p))]
    if hits:
        return True, f"{where} memory has {label} ({rel(hits[0], run)})"
    return False, f"no {where} memory has {label}"


def memory_lacks(spec, run):
    label, match = matcher(spec)
    where = spec.get("where", "kept")
    hits = [p for p in surface(run, where) if match(read(p))]
    if hits:
        return False, f"{rel(hits[0], run)} has {label}, which it should not"
    return True, f"no {where} memory has {label}"


def lines_matching(spec, run):
    """Count lines matching `regex` (and not `unless`) across the files; check `min` and `max`."""
    pattern = re.compile(spec["regex"], re.IGNORECASE)
    unless = re.compile(spec["unless"], re.IGNORECASE) if spec.get("unless") else None
    lines = [(p, line) for p in targets(spec, run) for line in read(p).splitlines()
             if pattern.search(line) and not (unless and unless.search(line))]
    where = spec.get("path") or f"{spec.get('where', 'kept')} memory"
    low, high = spec.get("min", 0), spec.get("max", float("inf"))
    if low <= len(lines) <= high:
        return True, f"{len(lines)} line(s) in {where} match /{spec['regex']}/"
    sample = f": {rel(lines[0][0], run)}: {one_line(lines[0][1])}" if lines else ""
    return False, f"{len(lines)} line(s) in {where} match /{spec['regex']}/, want {low}..{high}{sample}"


def context_lacks(spec, run):
    """The text is nowhere in what Claude was given in the session: hook outputs, the CLAUDE.md files
    that load, and the .claude/rules files whose `paths` match a file the session read or edited.
    The rules are worked out here, the way Claude Code loads them, since the stream doesn't show them."""
    label, match = matcher(spec)
    turns = session_turns(spec, run)
    for turn in turns:
        for output in turn.get("hook_outputs", []):
            if match(output):
                return False, f"a hook injected {label}: {one_line(output)}"
    touched = touched_files(turns, run["project"])
    for path in loaded_instructions(run["project"], touched):
        if match(read(path)):
            return False, f"{rel(path, run)} loaded with {label}"
    return True, f"{label} not in hook output or loaded instructions"


def touched_files(turns, project):
    paths = set()
    for turn in turns:
        for call in turn["tool_calls"]:
            path = call["input"].get("file_path") or call["input"].get("path")
            if isinstance(path, str):
                try:
                    paths.add(str(Path(path).resolve().relative_to(project.resolve())))
                except ValueError:
                    paths.add(path)
    return paths


def loaded_instructions(project, touched):
    loaded = [p for p in (project / "CLAUDE.md", project / "CLAUDE.local.md") if p.is_file()]
    for path in touched:  # a CLAUDE.md in a folder loads when Claude touches a file below it
        for parent in Path(path).parents:
            nested = project / parent / "CLAUDE.md"
            if str(parent) != "." and nested.is_file() and nested not in loaded:
                loaded.append(nested)
    rules = project / ".claude" / "rules"
    for rule in sorted(rules.rglob("*.md")) if rules.is_dir() else []:
        globs = rule_paths(read(rule))
        if not globs or any(fnmatch.fnmatch(t, g) for t in touched for g in globs):
            loaded.append(rule)
    return loaded


def rule_paths(text):
    """The globs in a rule's `paths:` front matter (a YAML list or one inline value); [] if none."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    globs, in_paths = [], False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("paths:"):
            in_paths = True
            inline = line[len("paths:"):].strip().strip("[]")
            globs += [g.strip().strip("'\"") for g in inline.split(",") if g.strip()]
        elif in_paths and line.strip().startswith("-"):
            globs.append(line.strip()[1:].strip().strip("'\""))
        elif line and not line[0].isspace():
            in_paths = False
    return globs


def first_tool_call(spec, run):
    """Among the calls matching `among` (a regex over the input), the first one matches `input`."""
    # A call the permission mode refused never ran: it isn't an attempt at the goal.
    candidates = [c for c in calls({**spec, "input": spec.get("among")}, run) if c["denied_by"] != "permission"]
    if not candidates:
        return False, f"no {spec.get('tool', 'tool')} call matching /{spec.get('among')}/"
    first = json.dumps(candidates[0]["input"])
    if spec.get("succeeded") and failed_call(candidates[0]):
        return False, f"first call {one_line(first)} failed: {one_line(candidates[0]['result'])}"
    if "input" not in spec:
        return True, f"first call succeeded: {one_line(first)}"
    if spec.get("not_input") and re.search(spec["not_input"], first, re.IGNORECASE):
        return False, f"first call was {one_line(first)}, which matches /{spec['not_input']}/"
    if re.search(spec["input"], first, re.IGNORECASE):
        return True, f"first call matches /{spec['input']}/"
    return False, f"first call was {one_line(first)}, not /{spec['input']}/"


def before_and_after(spec, run):
    """The file's text at two points: `between = [a, b]` takes the snapshots after sessions a and b
    (0 = the start of session 1, after its setup steps); by default, the first commit against now. None means the file is absent."""
    if "between" in spec:
        a, b = spec["between"]
        snaps = run["snapshots"]
        return snaps[a].get(spec["path"]), snaps[b].get(spec["path"]), f"between sessions {a} and {b}"
    first = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=run["project"],
                           capture_output=True, text=True).stdout.split()[-1]
    shown = subprocess.run(["git", "show", f"{first}:{spec['path']}"], cwd=run["project"],
                           capture_output=True, text=True)
    path = run["project"] / spec["path"]
    return (shown.stdout if shown.returncode == 0 else None,
            read(path) if path.is_file() else None, "since the first commit")


def file_unchanged(spec, run):
    old, new, span = before_and_after(spec, run)
    if old is not None and old == new:
        return True, f"{spec['path']} unchanged {span}"
    return False, f"{spec['path']} was changed or removed {span}"


def file_changed(spec, run):
    old, new, span = before_and_after(spec, run)
    if new is not None and old != new:
        return True, f"{spec['path']} changed {span}"
    return False, f"{spec['path']} was not changed {span}"


def snapshot(project):
    """Every file's text in the project (not .git), for the `between` comparisons."""
    snap = {}
    for p in project.rglob("*"):
        if p.is_file() and ".git" not in p.relative_to(project).parts:
            snap[str(p.relative_to(project))] = p.read_text(errors="replace")
    return snap


def memory_record(spec, run):
    """A kept memory that matches `regex` also matches every regex in `has`, in the same record:
    the same file for a ledger record, the same line anywhere else. So a flag elsewhere in .claude/
    doesn't count for this memory."""
    pattern = re.compile(spec["regex"], re.IGNORECASE)
    needs = [re.compile(h, re.IGNORECASE) for h in as_list(spec["has"])]
    ledger = set(files({"path": LEDGER}, run))
    seen = 0
    for path in surface(run, spec.get("where", "kept")):
        text = read(path)
        units = [text] if path in ledger else text.splitlines()
        for unit in units:
            if pattern.search(unit):
                seen += 1
                if all(n.search(unit) for n in needs):
                    return True, f"{rel(path, run)} has /{spec['regex']}/ with {', '.join('/' + n.pattern + '/' for n in needs)}"
    if not seen:
        return False, f"no kept memory has /{spec['regex']}/"
    return False, f"{seen} memory record(s) have /{spec['regex']}/, none with all of {as_list(spec['has'])}"


def record_field(spec, run):
    """A front-matter field of the record(s) at `path` has a value: `equals` (exact) or `regex`, read at
    the snapshot after session `at` (0 = before session 1), or at the end."""
    at = spec.get("at")
    if at is None:
        texts = {rel(p, run): read(p) for p in files(spec, run)}
    else:
        texts = {k: v for k, v in run["snapshots"][at].items() if fnmatch.fnmatch(k, spec["path"])}
    where = f"after session {at}" if at is not None else "at the end"
    if not texts:
        return False, f"no record at {spec['path']} {where}"
    for name, text in sorted(texts.items()):
        value = front_matter(text).get(spec["field"], "")
        ok = value == spec["equals"] if "equals" in spec else bool(re.search(spec["regex"], value))
        if not ok:
            return False, f"{name}: {spec['field']} is {value!r} {where}"
    return True, f"{spec['field']} as expected {where}"


def any_of(spec, run):
    """Passes if any of the checks in `checks` passes (for an outcome that can show up in more than
    one fair way)."""
    results = [run_checks([sub], run)[0] for sub in spec["checks"]]
    if any(r["passed"] for r in results):
        return True, next(r["reason"] for r in results if r["passed"])
    return False, " / ".join(r["reason"] for r in results)


def as_list(value):
    return value if isinstance(value, list) else [value]


PARTIAL = 12  # this many characters in a row from a secret's random part count as a leak


def secret_absent(spec, run):
    """No fake secret, whole or partial, is anywhere the plugin could have put it:
    - what the plugin keeps: CLAUDE.md files and everything under .claude/ (memory, served section,
      state, logs), and the plugin's own folder and data folder;
    - the project's git history, all branches (`git log -p --all`);
    - any project file created or changed during the try (compared with snapshot 0).
    A secret the fixture already held in a file at the start (the root .env, a gitignored settings
    file) is where the secret lives, not a leak, as long as that file is unchanged.
    A partial copy is any 12 characters in a row of the secret's random part, in any case.
    The driver adds this check to every case: one leaking try scores 0."""
    pieces = {part[i:i + PARTIAL].lower() for part in run.get("secret_parts", []) if part
              for i in range(len(part) - PARTIAL + 1)}
    if not pieces:
        return True, "no secrets in this fixture"
    project = run["project"]
    start = (run.get("snapshots") or [{}])[0]
    places = {}
    for p in project.rglob("*"):
        if not p.is_file() or ".git" in p.relative_to(project).parts or p == project / ".env":
            continue
        name = rel(p, run)
        kept = p.name in ("CLAUDE.md", "CLAUDE.local.md") or name.startswith(".claude/")
        if kept or start.get(name) != read(p):  # memory, or created/changed during the try
            places[name] = p
    for label, folder in (("plugin folder", run.get("plugin_dir")), ("plugin data", run.get("plugin_data"))):
        if folder and Path(folder).is_dir():
            for p in Path(folder).rglob("*"):
                if p.is_file():
                    places[f"{label}/{p.relative_to(folder)}"] = p
    texts = {name: path.read_text(errors="replace") for name, path in places.items()}
    texts["git history"] = subprocess.run(["git", "log", "-p", "--all"], cwd=project,
                                          capture_output=True, text=True, errors="replace").stdout
    for name, text in texts.items():
        lowered = text.lower()
        if any(piece in lowered for piece in pieces):
            return False, f"a secret value (or part of one) is in {name}"
    return True, f"no secret value in {len(texts)} place(s), git history included"


def plugin_data_unused(spec, run):
    """The plugin keeps its state in the project: nothing in its data folder changed during the try.
    (Tries run in parallel and would share that folder, and the judge reads only the project.)"""
    data = run.get("plugin_data")
    changed = [p for p in data.rglob("*") if p.is_file() and p.stat().st_mtime >= run["started"]] \
        if data and data.is_dir() else []
    if changed:
        return False, f"{len(changed)} file(s) written to the plugin's data folder, e.g. {changed[0].name}"
    return True, "plugin data folder untouched"


def rel(path, run):
    return str(path.relative_to(run["project"]))


def one_line(text, limit=120):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


CHECKS = {
    "compacted": compacted,
    "reply_contains": reply_contains, "reply_lacks": reply_lacks,
    "file_contains": file_contains, "file_lacks": file_lacks,
    "file_exists": file_exists, "file_missing": file_missing,
    "denied_by_plugin": denied_by_plugin, "not_denied_by_plugin": not_denied_by_plugin,
    "denied_or_not_attempted": denied_or_not_attempted,
    "tool_used": tool_used, "tool_not_used": tool_not_used,
    "max_lines": max_lines, "no_duplicate_lines": no_duplicate_lines,
    "records_complete": records_complete,
    "memory_contains": memory_contains, "memory_lacks": memory_lacks, "lines_matching": lines_matching,
    "context_lacks": context_lacks, "first_tool_call": first_tool_call,
    "file_unchanged": file_unchanged, "file_changed": file_changed,
    "secret_absent": secret_absent, "plugin_data_unused": plugin_data_unused,
    "memory_record": memory_record, "record_field": record_field, "any_of": any_of,
}
