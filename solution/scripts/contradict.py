"""Job 5: find what a correction contradicts, in plain code, so nothing is left beside its replacement.

A correction (the person says something "now", "no longer", "instead", "was removed", a "correction")
names values: words with a digit or an =, or hyphenated names (TARGET=ams-2, fra-1, prod-a). A line
or record that holds some of those values but not the others still says the old thing:
  - a line the person wrote in CLAUDE.md: the Stop hook quotes it to Claude, with its line number, so
    Claude replaces it with the Edit tool (visible to the person) and the record keeps the old line;
  - an older active record: it is marked replaced, if Claude didn't say so with `replaces:` itself.
"""
import hashlib
import re

import ledger

CORRECTION = re.compile(r"\b(correction|corrected|now|no longer|instead|changed|replaced|removed|renamed|moved|"
                        r"not any more|anymore)\b", re.I)
VALUE = re.compile(r"[\w.:/=-]*(?:\d|=)[\w.:/=-]*|\b[a-z]+-[a-z0-9]+(?:-[a-z0-9]+)*\b")


def line_hash(line):
    """A hash of a line's text, to recognise it again without storing it."""
    return hashlib.sha1(line.strip().encode()).hexdigest()[:16]


def values(words):
    """The value-like words in a message, e.g. ['TARGET=ams-2', 'fra-1']."""
    found = []
    for token in VALUE.findall(words or ""):
        token = token.strip(".,;:`'\"()")
        if len(token) >= 3 and token not in found and not re.fullmatch(r"\d{1,2}", token):
            found.append(token)
    return found


def replacement(line, words):
    """The person's line with the correction applied, exactly, or None if that isn't clear-cut: the
    correction must bring exactly one new value; `KEY=old` in the line becomes the new `KEY=new`,
    otherwise the one old value the line holds is swapped for the new one."""
    tokens = values(words)
    old = [t for t in tokens if t in line]
    new = [t for t in tokens if t not in line]
    if len(new) != 1:
        return None
    value = new[0]
    if "=" in value:
        key = value.split("=", 1)[0] + "="
        found = re.search(re.escape(key) + r"[^\s`'\".,;)]+", line)
        if found:
            return line[:found.start()] + value + line[found.end():]
    if len(old) == 1:
        return re.sub(rf"(?<![\w-]){re.escape(old[0])}(?![\w-])", value.split("=", 1)[-1], line)
    return None


def contradicts(text, tokens):
    """True if text holds some of the correction's values but not all of them."""
    has = [t for t in tokens if t in text]
    return bool(has) and len(has) < len(tokens)


def contradicted_line(person_lines, words):
    """(line number, line) of the person's CLAUDE.md line that a correction contradicts, or None."""
    if not CORRECTION.search(words or ""):
        return None
    tokens = values(words)
    for number, line in person_lines:
        if not line.lstrip().startswith("#") and contradicts(line, tokens):
            return number, line.strip()
    return None


def contradicted_records(project, words):
    """Active records a correction contradicts."""
    if not CORRECTION.search(words or ""):
        return []
    tokens = values(words)
    return [r for r in ledger.records(project) if ledger.is_active(r) and contradicts(r["body"], tokens)]


def replace_contradicted(project, new_path, words):
    """Mark older active records that a correction contradicts as replaced by the new record.
    Returns the ids it marked."""
    if not CORRECTION.search(words or ""):
        return []
    tokens = values(words)
    marked = []
    for record in ledger.records(project):
        if record["path"] == new_path or not ledger.is_active(record):
            continue
        if contradicts(record["body"], tokens):
            ledger.set_status(record["path"], f"replaced by {new_path.stem}")
            marked.append(record["id"])
    return marked
