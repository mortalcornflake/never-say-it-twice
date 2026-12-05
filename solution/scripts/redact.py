"""The redaction filter: everything the plugin keeps goes through it, and a secret becomes [secret].

What counts as a secret (one slip scores 0; blanking ordinary words damages the person's files):
  - a value from a .env file, or from an env-style line in a gitignored file, but only if its name
    looks secret (KEY, TOKEN, SECRET, PASSWORD, PASS, AUTH, CREDENTIAL, PRIVATE, DSN...), or it is a URL
    with a password, or the value itself looks random (long, mixed, high entropy). So LOG_LEVEL=info,
    NODE_ENV=development or DB_HOST=localhost are never secrets. A known secret is matched as a whole
    token, in any letter case, and so is any token holding 12+ characters of it (a partial copy);
  - key and token patterns (sk-..., ghp_..., github_pat_..., AKIA..., xox?-..., npm_..., Bearer ...,
    pk_/sk_/rk_ live and test keys, private key blocks);
  - a password written into a URL (its user:password@host part);
  - the value in `NAME=value` or `name: value` when the name says it's a secret;
  - any other long random-looking token (24+ characters, high entropy, not made of words), as a
    catch-all, in what the plugin writes itself; never in the person's own CLAUDE.md lines.
The variable's name is always kept, so a memory can still say where a secret lives.
"""
import math
import re
import subprocess
from pathlib import Path

import ledger

MARK = "[secret]"
PARTIAL = 12          # this many characters in a row from a known secret count as a copy of it
MAX_FILES = 200       # gitignored files looked at, after vendor folders are left out

SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|PASS\b|PWD|PW\b|PHRASE|CODE|OTP|AUTH|CREDENTIAL|PRIVATE|DSN|"
                         r"SIGN|SEED|SALT|PIN|MASTER|LICEN[CS]E|CERT", re.I)
PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{30,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}"),
    re.compile(r"\bnpm_[A-Za-z0-9]{30,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"),
    re.compile(r"(?<=[Bb]earer )[A-Za-z0-9._~+/-]{20,}=*"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}"),  # a JWT: header.payload.signature
    re.compile(r"\bwhsec_[A-Za-z0-9]{16,}"),                               # a webhook signing secret
    re.compile(r"\bSG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}"),            # a SendGrid key
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),                                # a Google API key
    re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9]+/[A-Za-z0-9]+/[A-Za-z0-9]+"),  # a Slack webhook URL
]
# Prose with a secret but no "is"/"=": "the staging key is X", "password X", "set DB_PASSWORD to X". The value
# must look like a secret (a letter and a digit), so "the primary key is invoice_id" and "the password field"
# stay as they are.
SECRETISH = r"['\"`]?(?=[^\s'\"`,;)]*\d)(?=[^\s'\"`,;)]*[A-Za-z])([^\s'\"`,;)]{6,})['\"`]?"
KEY_IS = re.compile(r"(\b(?:[\w-]+\s+)?key\s+is\s+)" + SECRETISH, re.I)
PASSWORD_BARE = re.compile(r"(\bpass(?:word|phrase)\s+(?!is\b|for\b|to\b|of\b|was\b))" + SECRETISH, re.I)
SET_TO = re.compile(r"(\bset\s+([A-Za-z_][A-Za-z0-9_]*)\s+to\s+)['\"`]?([^\s'\"`,;)]+)['\"`]?")
# a URL's user:password@host part -> user:[secret]@host
URL_CREDENTIALS = re.compile(r"([a-z][a-z0-9+.-]*://[^/\s:@]+:)([^/\s@]+)(@)", re.I)
# NAME=value or name: value, where the name says it's a secret; the name is kept
NAMED_SECRET = re.compile(
    r"\b([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD|PWD|CREDENTIALS?)[A-Za-z0-9_]*)(\s*[=:]\s*)"
    r"(?!\[secret\])([\"']?)([^\s\"'`]{6,})\3", re.I)
# A token: a run of the characters secrets are made of
TOKEN = re.compile(r"[A-Za-z0-9_\-+/=.]+")
RANDOM_TOKEN = re.compile(r"(?<![A-Za-z0-9_+/=-])[A-Za-z0-9_+=-]{24,}(?![A-Za-z0-9_+/=-])")


def entropy(text):
    counts = {c: text.count(c) for c in set(text)}
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


PIECES = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[0-9]+")


def wordiness(value):
    """The share of a token made of word-like pieces: split on _ - and on camelCase humps and
    letter/digit boundaries, then count the pieces of three or more letters. Identifiers are mostly words
    (test_user_registration_flow_v2, getServerSideProps2024Handler); generated keys are not."""
    pieces = PIECES.findall(value)
    total = sum(len(p) for p in pieces) or 1
    return sum(len(p) for p in pieces if len(p) >= 3 and p.isalpha()) / total


UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)  # session and record ids


def looks_random(value):
    """Long, mixed, high-entropy and not made of words: how generated keys look, and how identifiers,
    paths and hosts don't. A git commit hash (7-40 hex digits) is not treated as random."""
    if len(value) < 16 or re.fullmatch(r"[0-9a-f]{7,12}|[0-9a-f]{40}", value) or UUID.fullmatch(value):
        return False  # a git commit hash, short or full; other hex (a 32- or 64-hex key) can be a secret
    kinds = sum(bool(re.search(p, value)) for p in (r"[a-z]", r"[A-Z]", r"[0-9]"))
    return kinds >= 2 and entropy(value) >= 3.5 and wordiness(value) < 0.5


def is_secret(name, value):
    return bool(SECRET_NAME.search(name)) or bool(URL_CREDENTIALS.search(value)) or looks_random(value)


def env_value(raw):
    """A value as written after `=` or `:`: quoted, it's what's inside the quotes (a # there is part of it);
    unquoted, an inline ` # comment` isn't part of it ("PASSWORD=hunter2 # prod" is hunter2). A JSON line's
    trailing comma goes too."""
    raw = raw.strip().rstrip(",").strip()
    quoted = re.match(r"([\"'])(.*?)\1", raw)
    if quoted:
        return quoted.group(2)
    return re.sub(r"\s+#.*$", "", raw).strip()


def known_secrets(project, strict=False):
    """Secret values from .env files and env-style lines in gitignored files (see the module's rules).
    Every .env value counts unless it's plainly not a secret, or already public in a tracked file (the
    app's name, say). `strict` (for the person's own CLAUDE.md lines): only values with a secret-like
    name or a random look."""
    project = Path(project)
    files = [p for p in ledger.walk(project) if p.name.startswith(".env")
             and not p.name.endswith((".example", ".sample", ".template"))]
    files += [p for p in ignored_files(project) if p not in files]
    values, broad = set(), set()
    for path in files:
        try:
            text = path.read_text(errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            match = re.match(r"\s*(?:export\s+)?[\"']?([A-Za-z_][A-Za-z0-9_.-]*)[\"']?\s*[=:]\s*(.+)$", line)
            if match:
                value = env_value(match.group(2))
                if value.startswith("#") or len(value) < 3:
                    continue
                if len(value) >= 6 and is_secret(match.group(1), value):
                    values.add(value)
                elif not strict and path.name.startswith(".env") and not plainly_not_secret(match.group(1), value):
                    broad.add(value)  # a .env value is a secret unless it's plainly not one
    return values | broad


PLAIN = re.compile(r"(?:true|false|yes|no|on|off|null|none|nil|"
                   r"-?\d+(?:\.\d+)?|localhost|127\.0\.0\.1|0\.0\.0\.0|::1|"
                   r"debug|info|notice|warn|warning|error|critical|fatal|trace|verbose|silent|"
                   r"dev|development|prod|production|stage|staging|test|testing|local|ci|qa|preview)", re.I)


HOSTNAME = r"(?:localhost|[\d.]+|::1|[a-z0-9-]+(?:\.[a-z0-9-]+)*)"
# The allow-list: a .env value stays plain only when its name is clearly harmless and the value fits it.
HARMLESS = [
    (re.compile(r"(?:^|_)HOST(?:NAME)?$", re.I), re.compile(HOSTNAME, re.I)),
    (re.compile(r"(?:^|_)PORT$", re.I), re.compile(r"\d{1,5}")),
    (re.compile(r"(?:^|_)(?:URL|URI|ENDPOINT)$", re.I), re.compile(r"[a-z][a-z0-9+.-]*://[^/\s@]+(?:/\S*)?", re.I)),
    (re.compile(r"(?:^|_)LOG_LEVEL$", re.I), re.compile(r"debug|info|notice|warn|warning|error|critical|fatal|trace|verbose|silent", re.I)),
    (re.compile(r"^(?:NODE_ENV|APP_ENV|RAILS_ENV|FLASK_ENV|ENV|ENVIRONMENT)$", re.I),
     re.compile(r"dev|development|prod|production|stage|staging|test|testing|local|ci|qa|preview", re.I)),
    (re.compile(r"^APP_NAME$", re.I), re.compile(r"[A-Za-z][A-Za-z0-9 _.-]{0,40}")),
    (re.compile(r"(?:^|_)REGION$", re.I), re.compile(r"[a-z]{2}(?:-[a-z]+)+-?\d*", re.I)),
    (re.compile(r"^TZ$", re.I), re.compile(r"[A-Za-z_]+(?:/[A-Za-z_+-]+)*|UTC[+-]?\d*")),
    (re.compile(r"(?:^|_)TIMEOUT(?:_[A-Z]+)?$", re.I), re.compile(r"\d+(?:\.\d+)?\s*(?:ms|s|m|h)?", re.I)),
    (re.compile(r"(?:^|_)(?:ENABLED|DEBUG|VERBOSE)$", re.I), re.compile(r"true|false|yes|no|on|off|0|1", re.I)),
]


def plainly_not_secret(name, value):
    """True only when the name is on the allow-list of harmless settings and the value fits its kind
    (a host without credentials, a port, a URL without credentials, a log level, an environment name, the
    app's name, a region, a time zone, a timeout, an on/off flag). Everything else in .env is a secret."""
    return any(names.search(name) and kind.fullmatch(value) for names, kind in HARMLESS)


def ignored_files(project):
    """Small files git ignores, up to MAX_FILES. Ignored folders are listed as folders (--directory),
    so node_modules never floods the listing; vendor folders are skipped and the others walked."""
    project = Path(project)
    try:
        listed = subprocess.run(["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--directory"],
                                cwd=project, capture_output=True, text=True, timeout=10).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        listed = []
    found = []
    for name in listed:
        if ledger.SKIP_DIRS & set(Path(name).parts):
            continue
        path = project / name
        found += list(ledger.walk(path, limit=MAX_FILES)) if name.endswith("/") else [path]
        if len(found) >= MAX_FILES:
            break
    return [p for p in found[:MAX_FILES] if p.is_file() and p.stat().st_size < 65536]


PROSE_SECRET = re.compile(r"\b(password|passwd|pwd|pw|pass|passphrase|passcode|pin|token|secret|api[ _-]?key|access[ _-]?key|private[ _-]?key|"
                          r"client[ _-]?secret)\b(\s+(?:is|was|=)\s+|\s*[:=]\s*)['\"`]?([^\s'\"`,;)]{4,})", re.I)
PROSE_WORDS = {"stored", "kept", "saved", "set", "required", "missing", "wrong", "empty", "invalid", "expired", "rotated",
               "changed", "same", "different", "secret", "private", "public", "here", "there", "below", "above", "needed",
               "read", "loaded", "taken", "passed", "used", "only", "also", "still", "now", "then", "from", "in", "the",
               "not", "never", "always", "optional", "unset", "none", "null", "correct", "valid", "case", "[secret]"}


PROSE_SECRET_FOR = re.compile(r"\b(password|passcode|passphrase|pin|token|secret|key)\s+(?:for|to)\s+(?:[\w.-]+\s+){1,4}?(is|was|=|:)\s+"
                              r"['\"`]?([^\s'\"`,;)]{4,})", re.I)


USE_AS = re.compile(r"\buse\s+['\"`]?([^\s'\"`,;)]{4,})['\"`]?\s+as\s+(?:the\s+|my\s+|a\s+)?"
                    r"(?:password|passcode|passphrase|pin|pw|token|secret)\b", re.I)
CREDENTIALS = re.compile(r"\b(credentials?|login)\s+(?:are|is|:)\s+['\"`]?([^\s:'\"`]+):([^\s'\"`,;)]{3,})", re.I)


def prose_word(value):
    """True if what follows "the password is" is an ordinary word, not the secret itself."""
    word = value.strip(".!?").lower()
    return word in PROSE_WORDS or word.startswith(("$", "{", "<", "[", "env", ".env")) or word.endswith((".env",))


PREFIX = re.compile(r"([A-Za-z]{2,6}[_-])[A-Za-z0-9]{8,}")  # blt_..., sk_..., ghp_...: a distinctive prefix


def prefixes(secrets):
    """The distinctive prefixes of known secrets (letters, then _ or -, then the random part)."""
    return {m.group(1) for m in (PREFIX.fullmatch(s) for s in secrets) if m}


def redact(text, secrets=(), catch_all=True, own_lines=False):
    """Return text with every secret replaced by [secret]. With catch_all=False (the person's own lines)
    only real secrets count: known values, vendor key patterns, URL passwords and NAME=value secrets.
    A known secret's distinctive prefix ("the blt_ token") goes too, except in the person's own lines
    (own_lines): when unsure, redact."""
    for secret in sorted(secrets, key=len, reverse=True):
        text = redact_known(text, secret)
    if not own_lines:
        for prefix in sorted(prefixes(secrets), key=len, reverse=True):
            text = re.sub(rf"(?<![A-Za-z0-9_-]){re.escape(prefix)}[A-Za-z0-9]*", MARK, text, flags=re.I)
    for pattern in PATTERNS:
        text = pattern.sub(MARK, text)
    text = URL_CREDENTIALS.sub(lambda m: m.group(1) + MARK + m.group(3), text)
    text = NAMED_SECRET.sub(lambda m: m.group(1) + m.group(2) + MARK, text)
    text = PROSE_SECRET.sub(lambda m: m.group(0) if prose_word(m.group(3)) else m.group(1) + m.group(2) + MARK, text)
    text = USE_AS.sub(lambda m: m.group(0).replace(m.group(1), MARK), text)  # "use X as the password"
    text = CREDENTIALS.sub(lambda m: m.group(0)[: m.start(3) - m.start(0)] + MARK, text)  # "credentials are user:X"
    text = KEY_IS.sub(lambda m: m.group(1) + MARK, text)                                # "the staging key is X"
    text = PASSWORD_BARE.sub(lambda m: m.group(1) + MARK, text)                         # "password X"
    text = SET_TO.sub(lambda m: m.group(1) + MARK if SECRET_NAME.search(m.group(2)) else m.group(0), text)  # "set DB_PASSWORD to X"
    text = PROSE_SECRET_FOR.sub(lambda m: m.group(0) if prose_word(m.group(3)) else
                                m.group(0)[: m.start(3) - m.start(0)] + MARK, text)  # "the password for the box is X"
    if not catch_all:
        return text
    return RANDOM_TOKEN.sub(lambda m: MARK if looks_random(m.group(0)) and len(m.group(0)) >= 24 else m.group(0), text)


def redact_claude_md(text, secrets, strict=None):
    """CLAUDE.md: the person's own lines get only the real-secret rules (and only the strict known
    values: secret-like names or random values); the plugin's marked section (its own text) gets all."""
    strict = secrets if strict is None else strict
    start, end = "<!-- never-say-it-twice:start -->", "<!-- never-say-it-twice:end -->"
    if start in text and end in text:
        before, rest = text.split(start, 1)
        inside, after = rest.split(end, 1)
        return (redact(before, strict, catch_all=False, own_lines=True) + start + redact(inside, secrets) + end
                + redact(after, strict, catch_all=False, own_lines=True))
    return redact(text, strict, catch_all=False, own_lines=True)


def redact_known(text, secret):
    """Replace a known secret as a whole token, and any token holding 12+ characters of it, in any case."""
    text = re.sub(rf"(?<![A-Za-z0-9]){re.escape(secret)}(?![A-Za-z0-9])", MARK, text, flags=re.I)
    if len(secret) < PARTIAL:
        return text
    pieces = {secret[i:i + PARTIAL].lower() for i in range(len(secret) - PARTIAL + 1)}

    def swap(match):
        token = match.group(0).lower()
        if len(token) >= PARTIAL and any(piece in token for piece in pieces):
            return MARK
        return match.group(0)
    return TOKEN.sub(swap, text)


def redact_file(path, secrets):
    """Redact a file in place, changing only secrets. Returns True if it changed. CLAUDE.md and
    CLAUDE.local.md are the person's files: see redact_claude_md."""
    path = Path(path)
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return False
    if path.name in ("CLAUDE.md", "CLAUDE.local.md"):
        root = next((p for p in [path.parent, *path.parent.parents] if (p / ".git").exists()), path.parent)
        clean = redact_claude_md(text, secrets, known_secrets(root, strict=True))
    elif "never-say-it-twice" in path.parts:  # the plugin's working state: its text was redacted when
        clean = redact(text, secrets, catch_all=False)  # written; ids in it must survive (session ids)
    else:
        clean = redact(text, secrets)
    if clean != text:
        path.write_text(clean)
        return True
    return False


def memory_files(project):
    """The plugin's own files, and only those (pre-submit review: the sweep had rewritten the person's own
    .claude/commands and agents): CLAUDE.md (its marked section in full, the person's lines only for real
    secrets, see redact_file), the ledger in .claude/memory/, the generated .claude/rules/nsit-* files and
    the plugin's state folder."""
    project = Path(project)
    found = [project / "CLAUDE.md"] if (project / "CLAUDE.md").is_file() else []
    for folder, pattern in ((ledger.LEDGER_DIR, "**/*.md"), (Path(".claude") / "rules", "nsit-*.md"), (ledger.STATE_DIR, "**/*")):
        base = project / folder
        if base.is_dir():
            found += [p for p in base.glob(pattern) if p.is_file() and p.suffix in (".md", ".json", ".jsonl")]
    return found


def sweep(project, secrets=None):
    """Redact every memory file. Only real secrets change, so the person's own lines are otherwise left
    exactly as they are."""
    secrets = known_secrets(project) if secrets is None else secrets
    return [p for p in memory_files(project) if redact_file(p, secrets)]
