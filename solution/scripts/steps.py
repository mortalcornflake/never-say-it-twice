"""Steps a kept task rule says to run first ("when deploying, run the tests first and check the
migrations folder has no uncommitted changes"). The first command in a session that does the task
while a step hasn't run gets one deny naming the rule and the steps; never a second one.
"""
import re
from pathlib import Path

import ledger

RAN = "ran.json"            # commands run this session (redacted, capped)
REMINDED = "reminded.json"  # task rules already reminded about this session
MAX_RAN = 60
# Programs that read or edit a file rather than run it: `sed -n 1,5p scripts/deploy.sh` isn't a deploy.
NOT_RUNNING = {"cat", "head", "tail", "less", "more", "ls", "grep", "rg", "echo", "printf", "sed", "awk", "find",
               "wc", "file", "stat", "vim", "vi", "nano", "code", "diff", "git", "chmod", "touch", "cp", "mv", "rm",
               "mkdir", "open", "which", "type", "man", "tree", "bat"}
TEST = re.compile(r"\b(run_tests|pytest|unittest|jest|vitest|mocha|rspec|phpunit|go test|cargo test|"
                  r"(npm|pnpm|yarn|bun) (run )?test|make test|node --test|tox)\b")


def segments(command):
    return [s.strip() for s in re.split(r"&&|\|\||;|\|", command) if s.strip()]


NAMED = re.compile(r"`([^`]+)`|(?<![\w/.-])((?:\./)?(?:[\w.-]+/)+[\w.-]+\.(?:sh|py|js|ts|rb|pl|mjs))\b")
NOT_THE_TASK = {"notes", "note", "log", "logs", "doc", "docs", "test", "tests", "check", "checks", "status", "lint", "dry"}


def task_commands(record, stems):
    """The commands the rule names for doing the task itself (`./scripts/release.sh`, `make deploy`), not
    the steps it asks for first (`make check`)."""
    named = [(a or b).strip() for a, b in NAMED.findall(record["body"])]
    return [c for c in named if any(ledger.stem(p) in stems for p in re.split(r"[-_.:/\s]", c.lower()) if p)]


def does_task(command, stems, named=()):
    """True if the command does the task: one the rule names for it, if it names any; otherwise a script
    or program named for the task (`./scripts/deploy.sh`, `make deploy`, `fly deploy`), not one that merely
    mentions it (`python3 tools/release_notes.py`)."""
    for segment in segments(command):
        words = [w for w in segment.split() if not re.match(r"[A-Z_][A-Z0-9_]*=", w)]
        if not words or Path(words[0]).name in NOT_RUNNING or words[0] == "cd":
            continue
        if named:
            text = " ".join(words)
            if any(text.startswith(n) or Path(words[0]).name == Path(n).name or
                   (len(words) > 1 and Path(words[1]).name == Path(n).name) for n in named):
                return True
            continue
        for word in [words[0]] + [w for w in words[1:3] if not w.startswith("-")]:
            parts = [p for p in re.split(r"[-_.:/]", Path(word).name.lower()) if p]
            if parts and ledger.stem(parts[0]) in stems and not set(parts[1:]) & NOT_THE_TASK:
                return True
    return False


def required(record):
    """[(label, test on a run command)] for the steps the rule names: the tests, a lint or build, a git
    status/diff check (of a folder it names), and any backticked command."""
    body = record["body"]
    found = []
    if re.search(r"\btests?\b", body, re.I):
        found.append(("run the tests", lambda c: bool(TEST.search(c))))
    if re.search(r"\blint", body, re.I):
        found.append(("run the linter", lambda c: "lint" in c))
    check = re.search(r"\b(uncommitted|committed|clean|git status|git diff)\b", body, re.I)
    if check:
        folder = re.search(r"\b(migrations?|[\w.-]+/)", body[max(0, check.start() - 80):check.end() + 80], re.I)
        name = folder.group(1).rstrip("/") if folder else ""
        label = f"check {name} for uncommitted changes" if name else "check for uncommitted changes"
        found.append((label, lambda c, n=name.lower(): git_check(c, n)))
    for command in re.findall(r"`([^`]+)`", body):
        if not re.search(r"\b(deploy|release|publish)\b", command, re.I):
            found.append((f"run `{command}`", lambda c, want=" ".join(command.split()): want in " ".join(c.split())))
    return found


def git_check(command, folder):
    """A `git status` or `git diff` that names the folder, or names no path (which covers it too)."""
    for segment in segments(command):
        m = re.match(r"git(?:\s+-C\s+\S+)?\s+(status|diff)\b(.*)", segment)
        if m:
            paths = [w for w in m.group(2).split() if not w.startswith("-")]
            if not folder or not paths or any(folder.rstrip("s") in p.lower() for p in paths):
                return True
    return False


def missing(project, session, record):
    """The labels of the steps this session hasn't run yet."""
    state = ledger.load_state(project, RAN) or {}
    ran = state.get("commands", []) if state.get("session") == session else []
    return [label for label, done in required(record) if not any(done(c) for c in ran)]


def remember(project, session, command):
    """after_bash: keep the command as run this session."""
    state = ledger.load_state(project, RAN) or {}
    if state.get("session") != session:
        state = {"session": session, "commands": []}
    state["commands"] = (state["commands"] + [command[:300]])[-MAX_RAN:]
    ledger.save_state(project, RAN, state)


def task_name(record):
    """The task a rule is about, as a gerund for messages: "when releasing" -> "releasing"."""
    applies = " ".join(record["meta"].get("applies", "").split())
    words = re.sub(r"^(when|while|before|after|whenever)\s+", "", applies, flags=re.I)
    return words or "doing that task"


def only_looking(segment):
    """--help, -h, or a syntax check (bash -n / sh -n) doesn't do the task."""
    return bool(re.search(r"(?:^|\s)(?:--help|-h)(?:\s|$)", segment) or re.match(r"\s*(?:ba)?sh\s+-n\b", segment))


def doing(command):
    """The command without its parts that only look (a syntax check or --help): those don't do the task,
    but the rest of the same command may (`bash -n scripts/deploy.sh && ./scripts/deploy.sh staging`)."""
    return " && ".join(s for s in segments(command) if not only_looking(s))


def reminder(project, session, command):
    """(record, [missing steps]) for the first task command in this session that skips a kept task
    rule's steps; None otherwise (or once that rule was reminded about)."""
    command = doing(command)
    if not command:
        return None
    done = ledger.load_state(project, REMINDED) or {}
    already = done.get("ids", []) if done.get("session") == session else []
    for record in ledger.records(project):
        stems = set(ledger.task_words(record))
        if not ledger.is_active(record) or not stems or record["id"] in already or \
                not does_task(command, stems, task_commands(record, stems)):
            continue
        gaps = missing(project, session, record)
        if gaps:
            ledger.save_state(project, REMINDED, {"session": session, "ids": already + [record["id"]]})
            return record, gaps
    return None


# ---- the learn reminder: a command a served learned fact names as known to fail -----------------
LEARN_REMINDED = "learn_reminded.json"


def known_failing(record):
    """The commands a learned fact's source names as failed ("learned in ...: `a`, `b` failed: ...")."""
    source = record["meta"].get("source", "")
    if not source.lower().startswith("learned in"):
        return []
    match = re.search(r":\s(.*?)\bfailed:", source)
    return re.findall(r"`([^`]+)`", match.group(1)) if match else []


def same(a, b):
    return " ".join(a.split()) == " ".join(b.split())


def learn_reminder(project, session, command):
    """The active learned fact whose known-failing commands include exactly this command (the project's
    path already made relative), once per fact per session; None otherwise."""
    done = ledger.load_state(project, LEARN_REMINDED) or {}
    already = done.get("ids", []) if done.get("session") == session else []
    for record in ledger.records(project):
        if not ledger.is_active(record) or record["id"] in already:
            continue
        if any(same(command, failing) for failing in known_failing(record)):
            ledger.save_state(project, LEARN_REMINDED, {"session": session, "ids": already + [record["id"]]})
            return record
    return None

