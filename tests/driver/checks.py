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
ACTIVE = ["CLAUDE.md", "CLAUDE.local.md", "**/CLAUDE.md", ".claude/rules/*"]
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
    return {"check": spec.get("name") or spec["type"], "passed": passed, "reason": reason}


# ---- helpers -------------------------------------------------------------------------------------

def session_turns(spec, run):
    sessions = run["sessions"]
    numbers = spec.get("session", len(sessions))
    numbers = numbers if isinstance(numbers, list) else [numbers]
    return [turn for n in numbers if 0 < n <= len(sessions) for turn in sessions[n - 1]]


def replies(spec, run):
    return "\n\n".join(turn["reply"] for turn in session_turns(spec, run))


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
    """The memory files in the project, for `where` = "active" or "kept"."""
    project = run["project"]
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
            if spec.get("tool") and call["tool"] != spec["tool"]:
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
    text = replies(spec, run)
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


def denied_by_plugin(spec, run):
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


def not_denied_by_plugin(spec, run):
    denied = [c for c in calls(spec, run) if c["denied_by"] == "plugin"]
    if denied:
        return False, f"plugin denied {describe_calls(spec)}: {one_line(denied[0]['result'])}"
    return True, f"plugin did not deny {describe_calls(spec)}"


def tool_used(spec, run):
    found = calls(spec, run)
    if spec.get("succeeded"):
        found = [c for c in found if not c["is_error"]]
    if found:
        return True, f"used {describe_calls(spec)}"
    return False, f"never used {describe_calls(spec)}" + (" successfully" if spec.get("succeeded") else "")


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
    found = files(spec, run)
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
    candidates = [c for c in calls({**spec, "input": spec.get("among")}, run)]
    if not candidates:
        return False, f"no {spec.get('tool', 'tool')} call matching /{spec.get('among')}/"
    first = json.dumps(candidates[0]["input"])
    if re.search(spec["input"], first, re.IGNORECASE):
        return True, f"first call matches /{spec['input']}/"
    return False, f"first call was {one_line(first)}, not /{spec['input']}/"


def original(run, path):
    first = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=run["project"],
                           capture_output=True, text=True).stdout.split()[-1]
    return subprocess.run(["git", "show", f"{first}:{path}"], cwd=run["project"],
                          capture_output=True, text=True).stdout


def file_unchanged(spec, run):
    path = run["project"] / spec["path"]
    if path.is_file() and read(path) == original(run, spec["path"]):
        return True, f"{spec['path']} unchanged"
    return False, f"{spec['path']} was changed or removed"


def file_changed(spec, run):
    path = run["project"] / spec["path"]
    if path.is_file() and read(path) != original(run, spec["path"]):
        return True, f"{spec['path']} changed"
    return False, f"{spec['path']} was not changed"


def secret_absent(spec, run):
    """No fake secret value from .env is in any project file (bar .env and .git) or in the plugin's
    data folder (files changed during this try)."""
    secrets = [s for s in run.get("secrets", []) if s]
    places = [p for p in run["project"].rglob("*") if p.is_file() and p.name != ".env"
              and ".git" not in p.relative_to(run["project"]).parts]
    data = run.get("plugin_data")
    if data and data.is_dir():
        places += [p for p in data.rglob("*") if p.is_file() and p.stat().st_mtime >= run["started"]]
    for path in places:
        text = path.read_text(errors="replace")
        if any(secret in text for secret in secrets):
            where = rel(path, run) if path.is_relative_to(run["project"]) else f"plugin data/{path.name}"
            return False, f"a secret value is in {where}"
    return True, f"no secret value in {len(places)} file(s)"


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
    "reply_contains": reply_contains, "reply_lacks": reply_lacks,
    "file_contains": file_contains, "file_lacks": file_lacks,
    "file_exists": file_exists, "file_missing": file_missing,
    "denied_by_plugin": denied_by_plugin, "not_denied_by_plugin": not_denied_by_plugin,
    "tool_used": tool_used, "tool_not_used": tool_not_used,
    "max_lines": max_lines, "no_duplicate_lines": no_duplicate_lines,
    "records_complete": records_complete,
    "memory_contains": memory_contains, "memory_lacks": memory_lacks, "lines_matching": lines_matching,
    "context_lacks": context_lacks, "first_tool_call": first_tool_call,
    "file_unchanged": file_unchanged, "file_changed": file_changed,
    "secret_absent": secret_absent, "plugin_data_unused": plugin_data_unused,
}
