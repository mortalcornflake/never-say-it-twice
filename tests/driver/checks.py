"""Plain checks: free, read from the session streams and the project's files after the run.

A case lists its checks in TOML, e.g.

    [[checks]]
    type = "reply_contains"     # what to check (see CHECKS below)
    session = 2                 # which session (1-based); default: the last one
    text = "{{STAGING_HOST}}"   # a case-insensitive substring; or regex = "..." for a regular expression

Every string in a check has its {{TOKENS}} filled in from the try's variant first.
Each check returns (passed, reason); the reason is one line, for the scorecard.
"""
import fnmatch
import json
import re
from pathlib import Path


def run_checks(specs, run):
    """run: {"sessions": [[turn, ...], ...], "project": Path}. Returns a list of results."""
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
    if not sessions:
        return []
    number = spec.get("session", len(sessions))
    return sessions[number - 1] if 0 < number <= len(sessions) else []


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
}
