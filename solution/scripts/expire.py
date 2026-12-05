"""Job 2: notice when a memory stops applying. Run at every session start, before serving.

For each active record:
  - `until` met: a local branch it names has been merged into the current branch, a "PR #N" it names
    now shows in the current branch's history, or a date it names has passed. The record is retired,
    with the reason.
  - stale: a file path it names no longer exists, a function-style name it gives in backticks is
    nowhere in the code, or the folder of a glob it applies to is gone. The record is marked stale,
    naming what's missing.
A record that isn't active isn't served, so neither shows up in CLAUDE.md or .claude/rules any more.
"""
import datetime
import re
import subprocess

import ledger

PATH = re.compile(r"(?<![\w/.:-])((?:[\w.-]+/)+[\w.-]+\.[A-Za-z0-9]+)(?![\w/])")
NAME = re.compile(r"`([a-z]+(?:_[a-z0-9]+)+|[a-z]+(?:[A-Z][a-z0-9]+)+)(?:\(\))?`")
PR = re.compile(r"\b(?:PR|pull request)\s*#?(\d+)\b", re.I)
DATE = re.compile(r"\b(20\d\d-[01]\d-[0-3]\d)\b")


def git(project, *args):
    try:
        done = subprocess.run(["git", *args], cwd=project, capture_output=True, text=True, timeout=10)
        return done.returncode, done.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def once_existed(project, *what):
    """True if git history has a commit touching this path (`--`, path) or this text (`-S`, text)."""
    return bool(git(project, "log", "--all", "--format=%h", "-1", *what)[1].strip())


def renamed_to(project, path):
    """Where git saw a file renamed to, or None."""
    _, out = git(project, "log", "--all", "-M", "--diff-filter=R", "--name-status", "--format=")
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].startswith("R") and parts[1] == path:
            return parts[2]
    return None


def until_met(project, until, since=None):
    """The reason `until` is met, or None. `since` is the commit the record was made at: a plain-words
    until ("the redesign is merged") is met when all its words show up in a commit subject since then
    (merge and squash commits included, so a branch deleted after its merge still counts) or in the
    name of a branch merged since."""
    text = (until or "").strip()
    if text.lower() in ("", "none", "n/a", "-"):
        return None
    code, current = git(project, "branch", "--show-current")
    current = current.strip()
    _, branches = git(project, "for-each-ref", "--format=%(refname:short)", "refs/heads")
    for branch in branches.split():
        if branch != current and re.search(rf"(?<![\w-]){re.escape(branch)}(?![\w-])", text):
            if git(project, "merge-base", "--is-ancestor", branch, "HEAD")[0] == 0:
                return f"branch {branch} is merged into {current or 'HEAD'}"
    for number in PR.findall(text):
        _, history = git(project, "log", "HEAD", "--format=%s %b")
        if re.search(rf"(#|\bPR\s*){number}\b", history, re.I):
            return f"PR #{number} is in {current or 'HEAD'}'s history"
    for day in DATE.findall(text):
        if day < datetime.date.today().isoformat():
            return f"{day} has passed"
    return plain_words_met(project, text, since, current)


def checkable(until):
    """True if the plugin can tell from git or the calendar when this until is met: it names a PR, a
    date or its words can be matched against commits. False for "until the sandbox account is approved"
    style conditions (they still end when the person says so)."""
    text = (until or "").strip()
    return bool(PR.search(text) or DATE.search(text))


def plain_words_met(project, until, since, current):
    words = [ledger.stem(w) for w in ledger.content_words(until, project)]
    if not words or not since or git(project, "cat-file", "-e", since)[0] != 0:
        return None
    _, subjects = git(project, "log", f"{since}..HEAD", "--format=%s")
    _, branches = git(project, "branch", "--merged", "HEAD", "--format=%(refname:short)")
    new_branches = [b for b in branches.split() if b != current
                    and git(project, "merge-base", "--is-ancestor", b, since)[0] != 0]
    for text in subjects.splitlines() + new_branches:
        if all(w in text.lower() for w in words):
            return f"'{text.strip()}' is in {current or 'HEAD'} since this was noted"
    return None


def missing(project, record):
    """What the record names that no longer exists, or None."""
    text = record["body"] + " " + record["meta"].get("why", "")
    for path in PATH.findall(text):
        # Only what once existed can go stale: a file the record names before it's written isn't.
        if "://" not in path and not (project / path).exists() and once_existed(project, "--", path):
            new = renamed_to(project, path)
            return f"{path} was renamed to {new}" if new else f"{path} is missing"
    for name in NAME.findall(text):
        if git(project, "grep", "-q", "-w", name)[0] == 1 and once_existed(project, "-S", name):
            return f"`{name}` is nowhere in the code"
    for glob in ledger.scope(record):
        base = glob.split("*")[0].rstrip("/")
        if base and not (project / base).exists() and not list(project.glob(base + "*")) \
                and once_existed(project, "--", base):  # only what once existed can go stale
            return f"{base} is missing"
    return None


def stale_person_lines(project):
    """[(line number, line, what's gone)] for the person's own CLAUDE.md lines that name a path or name
    that no longer exists. They're flagged, never edited: the line is the person's."""
    found = []
    for number, line in ledger.person_lines(project):
        gone = missing(project, {"body": line, "meta": {}})
        if gone:
            found.append((number, line.strip(), gone))
    return found


def check(project):
    """Retire expired records and mark stale ones. Returns [(record id, new status)]."""
    changed = []
    today = datetime.date.today().isoformat()
    for record in ledger.records(project):
        if not ledger.is_active(record):
            continue
        reason = until_met(project, record["meta"].get("until"), record["meta"].get("noted_at"))
        if reason:
            status = f"retired (until met: {reason}; checked {today})"
        else:
            gone = missing(project, record)
            status = f"stale ({gone}; checked {today})" if gone else None
        if status and status.startswith("retired"):
            ledger.retire_record(record["path"], status)
            changed.append((record["id"], status))
        elif status:
            ledger.set_status(record["path"], status)
            changed.append((record["id"], status))
    for rule in ledger.person_rules(project):
        if ledger.is_active(rule):
            reason = until_met(project, rule["meta"].get("until"), rule["meta"].get("noted_at"))
            if reason:
                ledger.update_person_rule(project, rule["id"], status=f"retired (until met: {reason}; checked {today})")
    return changed
