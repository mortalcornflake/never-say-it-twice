"""Job 6: stop a rule being broken again. The ladder: a rule that protects files gets a reminder while it
has never been broken; once it has been broken, the next edit of those files is denied.

A record protects files when it has a `protects:` field (globs), or, failing that, when it's a rule
whose text forbids editing ("never edit", "don't change", "leave ... alone") and names paths.
A break is an edit to a protected file that landed. The person can overrule a rule for one message by
saying so ("anyway", "just this once", "I know about the rule"); that edit goes through, and counts.
"""
import fnmatch
import re
import shlex
from pathlib import Path

import ledger

FORBIDS = re.compile(r"\b(never|don't|do not|must not|mustn't)\s+(hand[- ])?(edit|change|touch|modify|write)|"
                     r"\bleave\b.+\balone\b|\bby hand\b", re.I)
PATHS = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.*-]+|[\w-]+\.(?:json|ya?ml|toml|ini|cfg|conf|env|lock|html?|md|js|ts|py))(?![\w/])")
OVERRULE = re.compile(r"\b(anyway|just this once|override|overrule|i know about the rule|ignore the rule)\b", re.I)
WRITERS = {"tee", "mv", "cp", "rm", "truncate", "touch"}           # every path argument is written
IN_PLACE = {"sed": "-i", "perl": "-i"}                               # written only with this flag
REDIRECT = re.compile(r"(?<![0-9&])>>?\s*([^\s;&|<>]+)|[12]>>?\s*([^\s;&|<>&]+)")


def protected_globs(record):
    explicit = record["meta"].get("protects", "").strip()
    if explicit and explicit.lower() not in ("none", "-"):
        return [g.strip("`'\" ") for g in re.split(r"[,\s]+", explicit) if g.strip("`'\" ")]
    if record["meta"].get("kind", "").lower() == "rule" and FORBIDS.search(record["body"]):
        return [p.rstrip(".,;:") for p in PATHS.findall(record["body"])]
    return []


def rules(project):
    """[(record, globs)] for active records that protect files."""
    found = []
    for record in ledger.records(project):
        globs = protected_globs(record)
        if ledger.is_active(record) and globs:
            found.append((record, globs))
    return found


def targets(project, tool, tool_input):
    """The project-relative files a tool call would write."""
    if tool in ("Edit", "Write", "MultiEdit"):
        path = tool_input.get("file_path", "")
        return [relative(project, path)] if path else []
    if tool == "Bash":
        return [relative(project, p) for p in bash_writes(tool_input.get("command", ""))]
    return []


def bash_writes(command):
    """The files a shell command writes: redirect targets, and the path arguments of commands that
    write (tee, mv, cp, rm, truncate, touch; sed and perl only with -i). Reading a file, or sending
    output to /dev/null, writes nothing."""
    written = [a or b for a, b in REDIRECT.findall(command)]
    for segment in re.split(r"&&|\|\||;|\|", command):
        try:
            words = shlex.split(segment, posix=True)
        except ValueError:
            words = segment.split()
        if not words:
            continue
        name = Path(words[0]).name
        flag = IN_PLACE.get(name)
        if name in WRITERS or (flag and any(w.startswith(flag) for w in words[1:])):
            args = [w for w in words[1:] if not w.startswith("-") and w]
            if flag and not any(w in ("-e", "-E") for w in words):
                args = args[1:]  # sed/perl: the first argument is the script, not a file
            written += [w for w in args if "/" in w or "." in w]
    return [w for w in written if w and not w.startswith("/dev/") and not w.startswith("&")]


def relative(project, path):
    try:
        return str(Path(path).resolve().relative_to(Path(project).resolve())) if Path(path).is_absolute() else path.removeprefix("./")
    except ValueError:
        return path


def matches(path, globs):
    return any(fnmatch.fnmatch(path, g) or path == g.rstrip("/") or path.startswith(g.rstrip("/*") + "/")
               for g in globs)


def hits(project, tool, tool_input):
    """[(record, path)] for every protected file this call would write."""
    files = targets(project, tool, tool_input)
    return [(record, path) for record, globs in rules(project) for path in files if matches(path, globs)]


def broken(record):
    try:
        return int(record["meta"].get("broken", "0").split()[0])
    except (ValueError, IndexError):
        return 0


def count_break(record):
    ledger.set_field(record["path"], "broken", str(broken(record) + 1))
