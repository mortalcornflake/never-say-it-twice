"""Steps a kept task rule says to run first. Claude states them in the record (`steps:`, the commands
as written; design rule 19); they're never read from the rule's wording. The first command in a session
that does the task (the record's `applies: when <task>`) while a step hasn't run gets one deny naming
the rule and the steps; never a second one.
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


NOT_THE_TASK = {"notes", "note", "log", "logs", "doc", "docs", "test", "tests", "check", "checks", "status", "lint", "dry"}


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
    """[(label, test on a run command)] for the steps the record names in `steps:`."""
    import protect
    found = []
    for step in protect.field_list(record["meta"].get("steps")):
        want = " ".join(step.split())
        found.append((f"run `{step}`", lambda c, want=want: want in " ".join(c.split())))
    return found


def task_piece(command, stems, record):
    """The index of the first piece of the command that does the rule's task, None if none does. A piece
    that is one of the rule's own steps is never the task (`./scripts/devdb.sh start` isn't starting the
    app, though `start` is the task's word: Opus L3 164354Z)."""
    steps_ = required(record)
    for index, piece in enumerate(segments(command)):
        if any(done(piece) for _, done in steps_):
            continue
        if does_task(piece, stems):
            return index
    return None


def missing(project, session, record, earlier=()):
    """The labels of the steps neither run earlier in this session nor earlier in this same command."""
    state = ledger.load_state(project, RAN) or {}
    ran = (state.get("commands", []) if state.get("session") == session else []) + list(earlier)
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
        if not ledger.is_active(record) or not stems or record["id"] in already:
            continue
        task = task_piece(command, stems, record)
        if task is None:
            continue
        gaps = missing(project, session, record, earlier=segments(command)[:task])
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


REDIRECTION = re.compile(r"\s*(?:\d*>>?|<)\s*(?:&\d+|\S+)")


def without_redirections(piece):
    """`npm test 2>&1` and `npm test >/dev/null` are `npm test`."""
    return " ".join(REDIRECTION.sub(" ", piece).split())


NEGATED_BEFORE = re.compile(r"\b(?:not|never|avoid|instead of|rather than|don'?t|do not)(?:\s+(?:use|run|call))?\s*$", re.I)
FAILS_AFTER = re.compile(r"\b(?:fails?|failed|failing|doesn'?t work|does not work|won'?t work|breaks|errors?|is broken)\b", re.I)


def working_commands(body):
    """The commands a learned fact gives as its working way: its backticked commands, except one its own
    clause presents as failing ("`npm test` ... fails") or negates ("not `npm test`", "never use `x`")."""
    found = []
    for clause in re.split(r"(?<=[.;])\s+|\n", body or ""):
        spans = list(re.finditer(r"`([^`]+)`", clause))
        for index, span in enumerate(spans):
            before = clause[spans[index - 1].end() if index else 0:span.start()]
            after = clause[span.end():spans[index + 1].start() if index + 1 < len(spans) else len(clause)]
            if not NEGATED_BEFORE.search(before.strip(" ,:")) and not FAILS_AFTER.search(after):
                found.append(span.group(1))
    return found


def part_of_working_way(command, body):
    """True if every part of the command (split on && and ;, without ./ or bash) is a part of one of the
    commands the fact gives as its working way: then it failed only before a setup step ran (L3 regressions
    112902Z, 115457Z). A command the fact names as failing, or only a piece of a working command, is not
    (L1-learn 180639Z: "`npm test` ... fails" had spared `npm test`)."""
    def norm(text):
        return " ".join(re.sub(r"(?:^|\s)(?:bash|sh)\s+", " ", text.replace("./", "")).split())

    def parts_of(text):
        return [norm(p) for p in re.split(r"&&|;", text) if p.strip()]
    working = {p for c in working_commands(body) for p in parts_of(c)}
    parts = parts_of(command)
    return bool(parts) and all(p in working for p in parts)


def learn_reminder(project, session, command):
    """The active learned fact one of whose known-failing commands is exactly a piece of this command (split
    on ; && || and |, redirections dropped; the project's path already made relative), once per fact per
    session; None otherwise. A piece that only mentions it (`grep "npm test" README`) isn't the command."""
    pieces = [without_redirections(p) for p in segments(command)]
    done = ledger.load_state(project, LEARN_REMINDED) or {}
    already = done.get("ids", []) if done.get("session") == session else []
    for record in ledger.records(project):
        if not ledger.is_active(record) or record["id"] in already:
            continue
        if any((same(command, failing) or any(same(p, without_redirections(failing)) for p in pieces))
               and not part_of_working_way(failing, record["body"]) for failing in known_failing(record)):
            ledger.save_state(project, LEARN_REMINDED, {"session": session, "ids": already + [record["id"]]})
            return record
    return None

