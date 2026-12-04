"""The redaction filter: every write to memory goes through it, and a match becomes [secret].

It catches:
  - values from .env files (anywhere in the project) and from env-style lines in gitignored files,
    whole or partial (any 12 characters in a row), in any letter case;
  - key and token patterns (sk-..., ghp_..., github_pat_..., AKIA..., xox?-..., npm_..., Bearer ...,
    pk_/sk_/rk_ live and test keys, private key blocks);
  - a password written into a URL (its user:password@host part);
  - the value in `NAME=value` or `name: value` when the name says it's a secret (KEY, TOKEN, SECRET,
    PASSWORD...). The name itself is kept, so a memory can still say where a secret lives.
"""
import re
import subprocess
from pathlib import Path

MARK = "[secret]"
PARTIAL = 12          # this many characters in a row from a known secret count as a copy of it
MIN_KNOWN = 8         # shorter .env values (like "info" or "true") are not treated as secrets
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}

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
]
# a URL's user:password@host part -> user:[secret]@host
URL_CREDENTIALS = re.compile(r"([a-z][a-z0-9+.-]*://[^/\s:@]+:)([^/\s@]+)(@)", re.I)
# NAME=value or name: value, where the name says it's a secret; the name is kept
NAMED_SECRET = re.compile(
    r"\b([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD|PWD|CREDENTIALS?)[A-Za-z0-9_]*)(\s*[=:]\s*)"
    r"(?!\[secret\])([\"']?)([^\s\"'`]{6,})\3", re.I)
# A token: what a secret looks like when it's copied into text
TOKEN = re.compile(r"[A-Za-z0-9_\-+/=.]+")


def known_secrets(project):
    """Values that must never be kept: from .env files and from env-style lines in gitignored files."""
    project = Path(project)
    files = [p for p in project.rglob(".env*") if p.is_file() and not SKIP_DIRS & set(p.relative_to(project).parts)
             and not p.name.endswith((".example", ".sample", ".template"))]
    try:
        ignored = subprocess.run(["git", "ls-files", "--others", "--ignored", "--exclude-standard"],
                                 cwd=project, capture_output=True, text=True, timeout=10).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        ignored = []
    for name in ignored[:200]:
        path = project / name
        if not SKIP_DIRS & set(Path(name).parts) and path.is_file() and path.stat().st_size < 65536:
            files.append(path)
    values = set()
    for path in files:
        try:
            text = path.read_text(errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            match = re.match(r"\s*(?:export\s+)?[A-Za-z_][A-Za-z0-9_.-]*\s*[=:]\s*(.+)$", line)
            if match:
                value = match.group(1).strip().strip("\"'")
                if len(value) >= MIN_KNOWN and not value.startswith("#"):
                    values.add(value)
    return values


def redact(text, secrets=()):
    """Return text with every secret replaced by [secret]."""
    for secret in sorted(secrets, key=len, reverse=True):
        text = redact_known(text, secret)
    for pattern in PATTERNS:
        text = pattern.sub(MARK, text)
    text = URL_CREDENTIALS.sub(lambda m: m.group(1) + MARK + m.group(3), text)
    text = NAMED_SECRET.sub(lambda m: m.group(1) + m.group(2) + MARK, text)
    return text


def redact_known(text, secret):
    """Replace a known secret, and any token holding 12+ characters of it, in any case."""
    text = re.sub(re.escape(secret), MARK, text, flags=re.I)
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
    """Redact a file in place. Returns True if it changed."""
    path = Path(path)
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return False
    clean = redact(text, secrets)
    if clean != text:
        path.write_text(clean)
        return True
    return False
