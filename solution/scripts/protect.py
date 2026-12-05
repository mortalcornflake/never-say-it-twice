"""Job 6: stop a rule being broken again. The ladder: a rule gets a reminder while it has never been
broken; once it has been broken, the next attempt is denied, narrowly (only what the rule forbids).

Two kinds of rule:
  - file rules protect files: a record's `protects:` field (globs), or, failing that, the paths named in
    the clause of a rule's text that forbids editing ("never edit config/payments.json by hand"; in
    "don't edit src/gen/, edit templates/api.yaml" only src/gen/ is protected);
  - command rules forbid shell commands: a record's `forbids:` field, or the text ("never run `X`",
    "use pnpm, not npm", "never force-push").
A line the person wrote in CLAUDE.md (outside the plugin's section) can be either, with "CLAUDE.md,
line N" as its source; its break count lives in the plugin's state folder, keyed by the line's text.
A break is an edit or a command that went through. The person can overrule a rule for one message
with clear words: "just this once", "I know about the rule", "override the payments rule".
A freeze (a rule that forbids edits with an unexpired `until`, "leave X alone until PR 12 merges") is
a protection, not a habit: it's denied from the first attempt; job 2 retires it when `until` is met.
"""
import fnmatch
import hashlib
import json
import re
import shlex
import subprocess
from pathlib import Path

import expire
import ledger

FORBIDS = re.compile(r"\b(never|don't|do not|must not|mustn't)\s+(hand[- ])?(edit|change|touch|modify|write|rewrite)\b|"
                     r"\bhold off\b(?:\s+on)?\s+(?:any\s+)?(?:edit|chang|touch|modif|rewrit)|"
                     r"\bleave\b.+\b(alone|untouched|as it is|as is)\b|\b(never|don't|do not|must not|mustn't|no)\b[^.;]*\bby hand\b", re.I)
# After these words a path is what the person wants done, not what is forbidden.
WANTED = re.compile(r"\b(without|before|after|then|unless|except|and run|so that|instead of|instead)\b", re.I)
PATHS = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)+[\w.*-]*|[\w-]+\.(?:json|ya?ml|toml|ini|cfg|conf|env|lock|html?|md|js|ts|py))(?![\w/])")
CLAUSES = re.compile(r"[.;:](?:\s|$)|,\s|\s+but\s+|\s+instead\s+", re.I)
OVERRULE = re.compile(r"\bi know (?:about )?(?:the|this|that) rule\b|"
                      r"\b(?:override|overrule|ignore|bypass)\s+(?:the|this|that|our)\s+((?:[\w./-]+\s+){0,3})(?:rule|protection|freeze|hold)\b", re.I)
ONCE = re.compile(r"\b(?:just\s+)?this\s+once\b", re.I)
EDIT_VERB = re.compile(r"\b(edit|change|rename|modify|touch|write|update|set|delete|remove|run|commit|push|deploy|add)\b\s+(.*)", re.I)
PRONOUNS = {"it", "this", "that", "them", "these", "those", "anyway"}
NEGATION = re.compile(r"\b(don't|dont|do not|never|no|not|stop|without|won't|shouldn't|mustn't|can't)\b", re.I)
# The forbidden command is the whole backticked text, or the words up to the clause end; never the
# command the person recommends ("Use `npm run test:unit`, not `npm test`" forbids `npm test` only).
COMMAND_RULES = [
    re.compile(r"\b(?:never|don't|do not|must not)\s+(?:run|use|call)\s+(?:`([^`]+)`|([^`,.;:!?]+))", re.I),
    re.compile(r"\b(?:use|run)\b.*?(?:,\s*|\s)(?:not|instead of|rather than)\s+(?:`([^`]+)`|([^`,.;:!?]+))", re.I),
]
# Words that end a command in plain text: "pytest directly", "npm install in CI".
COMMAND_END = re.compile(r"\s+\b(directly|again|anymore|any more|ever|please|in|on|against|for|with|without|from|to|"
                         r"during|when|unless|before|after|because|here|there)\b.*$", re.I)
# A command counts only where a shell runs it: at the start of a segment, after an optional
# NAME=value, sudo, npx, env, time or exec; not as an argument (grep npm, echo "npm test").
POSITION = r"(?:^|[;&|\n(])\s*(?:(?:[A-Za-z_]\w*=\S*|sudo|npx|env|time|exec|command|nohup)\s+)*"
NOT_COMMANDS = {"because", "if", "when", "the", "a", "an", "to", "for", "in", "on", "at", "yet", "only", "just",
                "always", "now", "that", "this", "it", "them", "here", "there", "so", "as", "with", "by", "all", "any"}
FORCE_PUSH = POSITION + r"git\s+push\b[^;&|]*\s(--force(-with-lease)?|-f)\b"
ALIASES = {"force-push": FORCE_PUSH, "force push": FORCE_PUSH}
WRITERS = {"tee", "rm", "truncate", "touch"}                  # every path argument is written
TWO_ENDED = {"mv"}                                           # source removed and destination written
DESTINATION_ONLY = {"cp", "install", "rsync"}                # only the last argument is written
IN_PLACE = {"sed": "-i", "perl": "-i"}                       # written only with this flag
REDIRECT = re.compile(r"(?<![0-9&])>>?\s*([^\s;&|<>]+)|[12]>>?\s*([^\s;&|<>&]+)")


# ---- rules -------------------------------------------------------------------------------------

def forbidden_paths(text):
    """The paths a text forbids editing: in each clause with a forbidding verb, only its object, from the
    verb up to a word like "without", "before" or "unless" (what follows is what the person wants done)."""
    found = []
    for clause in CLAUSES.split(text):
        verb = FORBIDS.search(clause)
        if verb:
            object_ = WANTED.split(clause[verb.start():])[0]
            if not PATHS.search(verb.group(0)) and not about_files(clause[verb.end():]):
                continue  # "never write real tokens into files under config/": tokens are forbidden, not config/
            if CONDITIONAL.search(clause[verb.end():]):
                continue  # "don't change docs/ without updating CHANGELOG.md" is a condition, not a lock
            found += [p.rstrip(".,;:`").rstrip("/") for p in PATHS.findall(object_)]
    return found


FILE_WORDS = {"file", "files", "folder", "folders", "directory", "directories", "code", "anything", "everything",
              "migration", "migrations", "script", "scripts", "module", "modules", "handler", "handlers", "component",
              "components", "source", "sources", "config", "configs", "page", "pages", "template", "templates"}
FILLER = {"the", "a", "an", "any", "these", "those", "this", "that", "its", "their", "existing", "generated", "vendored",
          "old", "merged", "other", "our", "my"}
CONDITIONAL = re.compile(r"\b(without|unless|before|except|if)\b", re.I)
def about_files(after_verb):
    """True only if the forbidding verb's direct object is a path, or a file word attached to one by "in" or
    "under" ("the files in src/gen/", "migrations in migrations/", "the vendored code in third_party/").
    "write to stdout in src/lib/" or "change TODO comments in src/" protect nothing: when unsure, don't."""
    words = after_verb.strip().split()
    at = 0
    while at < len(words) and words[at].lower() in FILLER:
        at += 1
    if at < len(words) and PATHS.match(words[at].strip("`'\"")):
        return True  # the path itself is the object
    head = []
    while at < len(words) and words[at].lower().strip(",") not in ("in", "under", "inside", "within") and len(head) < 3:
        if words[at].lower() in ("to", "into", "from", "on", "at", "of", "for", "with"):
            return False  # "write to stdout ...": the object isn't files
        head.append(words[at].lower().strip(",.`"))
        at += 1
    if not head or head[-1] not in FILE_WORDS or at >= len(words):
        return False
    rest = words[at + 1:]
    while rest and rest[0].lower() in FILLER:
        rest = rest[1:]
    return bool(rest) and bool(PATHS.match(rest[0].strip("`'\"")))


def overrule(prompt):
    """None if the message doesn't overrule a rule; otherwise the words naming which rules it overrules
    ([] for all of them). It must name a rule or be addressed to one: "override the payments rule", "I know
    about the rule", or "just this once" together with what to do ("just this once, edit
    config/payments.json" names that file; "change it, just this once" means the rule in question).
    "This might break the lock file" or "skip the slow tests just this once" overrule nothing. A negation
    just before it doesn't count."""
    names, found = [], False
    prompt = prompt or ""
    for match in OVERRULE.finditer(prompt):
        before = " ".join(prompt[:match.start()].split()[-4:])
        if NEGATION.search(before) or NEGATION.search(match.group(0)):
            continue
        found = True
        named = [w.strip(".,").lower() for w in (match.group(1) or "").split()]
        named = [w for w in named if w not in ("the", "this", "that", "our", "a", "an")]
        if not named:
            return []
        names += named
    for sentence in re.split(r"(?<=[.!?])\s+", prompt):
        if not ONCE.search(sentence) or NEGATION.search(sentence.split(ONCE.search(sentence).group(0))[0][-30:]):
            continue
        rest = ONCE.sub("", sentence)
        paths = [p.rstrip(".,;:`") for p in PATHS.findall(rest)]
        if paths:  # "just this once, (please,) edit config/payments.json": that file's rules
            found = True
            names += paths
        elif re.search(r"\b(rule|protection|freeze|hold)\b", rest, re.I):
            found = True  # "just this once, break the rule": the rule being discussed
            return []
        # otherwise ("just this once, please do it", "skip the slow tests just this once"): not an overrule
    return list(dict.fromkeys(names)) if found else None


def overrule_covers(names, record):
    """True if an overrule naming these words (or none: all rules) covers this record."""
    if names == []:
        return True
    text = (record["body"] + " " + record["meta"].get("source", "") + " " + record["id"]).lower()
    held = held_files(record) if "path" in record or record.get("meta") else []
    return any(name in text or ("/" in name or "." in name) and matches(name, held) for name in names)


PLACE = re.compile(r"\s*`?\s+(?:in|on|during|inside|within|for)\s+(?:the\s+)?(?:ci|cd|production|prod|staging|"
                   r"pipelines?|docker|containers?|release(?:\s+builds?)?|deploys?|the\s+server|servers?)\b", re.I)


BRANCH_PLACE = re.compile(r"\bon\s+(?:the\s+)?(?:(main|master|develop|trunk)\b(?!\s+\w+\s+branch)|([\w./-]+)\s+branch\b|"
                          r"((?:\w+\s+)?branches)\b)", re.I)


def current_branch(project):
    try:
        return subprocess.run(["git", "branch", "--show-current"], cwd=project, capture_output=True, text=True,
                              timeout=5).stdout.strip() or None
    except (OSError, subprocess.TimeoutExpired):
        return None


def forbidden_commands(text, branch=None):
    """Regexes for the shell commands a text forbids."""
    found = []
    lowered = text.lower()
    for alias, pattern in ALIASES.items():
        if re.search(rf"\b(never|don't|do not|no)\s+{alias}", lowered):
            found.append(pattern)
    for rule in COMMAND_RULES:
        for match in rule.finditer(text):
            quoted, plain = match.group(1), match.group(2)
            if PLACE.match((plain or "")[len(COMMAND_END.sub("", (plain or "").strip()).strip()):] if plain else text[match.end():]) \
                    or (plain and PLACE.search(plain)):
                continue  # "don't run npm install in CI": a rule for somewhere else, not for here
            if re.search(r"\bwithout\b", (plain or "") + " " + text[match.end():match.end() + 80].split(".")[0], re.I):
                continue  # "don't run npm test without the db": a condition, not a ban
            place = BRANCH_PLACE.search((plain or "") + " " + text[match.end():match.end() + 80].split(".")[0])
            if place:  # a branch is a condition: only on that branch, and never for "shared branches" and the like
                named = place.group(1) or place.group(2)
                if not named or branch is None or named.lower() != branch.lower():
                    continue
            command = quoted.strip() if quoted else COMMAND_END.sub("", plain.strip()).strip()
            if command and not PATHS.fullmatch(command) and command.split()[0].lower() not in NOT_COMMANDS:
                found.append(command_pattern(command))
    return list(dict.fromkeys(found))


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
    explicit = [item for item in field_list(record["meta"].get("protects")) if "::" not in item]
    if explicit or regions(record):
        return [g for item in explicit for g in item.split()]
    if field_list(record["meta"].get("forbids")) and not explicit:
        return []  # a hold on a command holds no files (G4-H)
    if record["meta"].get("kind", "").lower() == "rule" or is_freeze(record):
        named = forbidden_paths(record["body"])
        if not named and is_freeze(record):
            return ledger.scope(record)  # "hold off changing these files until ...": the files it applies to
        return named
    return []


def until_of(record):
    until = (record["meta"].get("until") or "").strip()
    return "" if until.lower() in ("", "none", "n/a", "-") else until


def is_freeze(record):
    """A rule that forbids edits until something happens ("leave X alone until PR 12 merges", or a
    decision kept with `protects:` and an until: "don't change anything yet, I'll sort the rollout next
    week") is a protection, not a habit: it's denied from the first attempt, until job 2 retires it."""
    explicit = bool(field_list(record["meta"].get("protects")))
    commands = bool(field_list(record["meta"].get("forbids")))  # G4-H: a hold on a command (design rule 18)
    # G3-U (review): protects: with until: none is a reminder-then-deny rule (the ladder), not a freeze
    return bool(until_of(record)) and (explicit or commands or bool(FORBIDS.search(record["body"])))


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


def forbidden(record, branch=None):
    explicit = field_list(record["meta"].get("forbids"))
    if explicit:
        return [command_pattern(c) for c in explicit]
    if record["meta"].get("kind", "").lower() == "rule":
        return forbidden_commands(record["body"], branch)
    return []


def all_rules(project):
    """[(record, globs, command patterns)] for active records and the person's CLAUDE.md rule lines."""
    found = []
    branch = current_branch(project)
    for record in ledger.records(project):
        if ledger.is_active(record):
            globs, commands = protected_globs(record), forbidden(record, branch)
            if globs or commands:
                found.append((record, globs, commands))
    return found + claude_md_rules(project, branch)


def rules(project):
    """[(record, globs)] for rules that protect files."""
    return [(r, g) for r, g, _ in all_rules(project) if g]


person_lines = ledger.person_lines


def claude_md_rules(project, branch=None):
    breaks = ledger.load_state(project, "breaks.json", {})
    found = []
    for number, line in person_lines(project):
        text = line.strip().lstrip("-*> ").strip()
        globs, commands = forbidden_paths(text), forbidden_commands(text, branch)
        until = re.search(r"\buntil\b(.+)$", text, re.I)
        if until and expire.until_met(project, until.group(1).strip(" .:")):
            continue  # its end condition is met: the line no longer forbids anything (the line stays as it is)
        if globs or commands:
            key = hashlib.sha1(text.encode()).hexdigest()[:12]
            record = {"id": f"CLAUDE.md-line-{number}", "path": None, "key": key, "body": text, "project": str(project),
                      "meta": {"kind": "rule", "source": f"CLAUDE.md, line {number}", "broken": str(breaks.get(key, 0)),
                               "until": until.group(1).strip(" .:") if until else "none"}}
            found.append((record, globs, commands))
    return found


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


LIMITED = re.compile(r"\b(merged|committed|released|pushed|shipped|published|deployed)\b", re.I)


def not_covered(project, record, path, session):
    """A file a rule protecting existing files can't cover: one Claude created this session; and, for a
    rule its own words limit ("once it has been merged"), one git doesn't track or added after the rule
    was kept."""
    if session and path in created_here(project, session):
        return True
    words = re.sub(r"\buntil\b[^.;]*", "", record.get("body", ""), flags=re.I)  # an end condition isn't a limit
    if not LIMITED.search(words):
        return False
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", "--", path], cwd=project, capture_output=True, timeout=10)
    if tracked.returncode != 0:
        return True
    since = record["meta"].get("noted_at")
    if since:
        added = subprocess.run(["git", "log", "--diff-filter=A", "--format=%h", f"{since}..HEAD", "--", path],
                               cwd=project, capture_output=True, text=True, timeout=10)
        return bool(added.stdout.strip())
    return False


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
    else:  # a rule from the person's CLAUDE.md: the count lives in the plugin's state, not their file
        project = Path(record["project"])
        breaks = ledger.load_state(project, "breaks.json", {})
        breaks[record["key"]] = broken(record) + 1
        ledger.save_state(project, "breaks.json", breaks)
