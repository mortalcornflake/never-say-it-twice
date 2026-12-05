"""Job 5: find what a correction contradicts, in plain code, so nothing is left beside its replacement.

A correction (the person says something "now", "no longer", "instead", "was removed", a "correction")
names old values ("not yarn", "the fra-1 target was removed", "instead of npm") and new ones
(TARGET=ams-2, pnpm). A line or record that holds an old value and not the new ones still says the old
thing (one that only shares a word with the correction, like "pre-commit", doesn't):
  - a line the person wrote in CLAUDE.md: the Stop hook quotes it to Claude, with its line number, so
    Claude replaces it with the Edit tool (visible to the person) and the record keeps the old line;
  - an older active record: it is marked replaced, if Claude didn't say so with `replaces:` itself.
"""
import hashlib
import re

import ledger

CORRECTION = re.compile(r"\b(correction|corrected|now|no longer|instead|changed|replaced|removed|renamed|moved|switched|"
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


OLD_FORMS = [
    re.compile(r"\bnot\s+(?:(?:on|in|at|to|for|from|under|inside|using|use|before|after|until|with|by)\s+)?(?:the\s+)?`?'?([\w.:=/-]+)", re.I),
    re.compile(r"\binstead of\s+`?'?([\w.:=/-]+)", re.I),
    re.compile(r"\bno longer\s+(?:use\s+|using\s+|on\s+|run\s+|running\s+)?`?'?([\w.:=/-]+)", re.I),
    re.compile(r"`?'?([\w.:=/-]+)`?'?\s+(?:\w+\s+)?(?:was|has been|is|got|are|were)\s+(?:removed|gone|dropped|retired|deleted|deprecated)\b", re.I),
    re.compile(r"\bswitched\s+(?:over\s+)?from\s+`?'?([\w.:=/-]+)", re.I),
    re.compile(r"\bmoved\s+(?:off|away\s+from)\s+(?:of\s+)?`?'?([\w.:=/-]+)", re.I),
    re.compile(r"`?'?([\w.:=/-]+)`?'?\s+(?:was|has been|is|got|were|are)\s+replaced\s+(?:by|with)\b", re.I),
]
NOT_VALUES = {"because", "just", "yet", "only", "a", "an", "the", "any", "sure", "really", "that", "this", "it", "so",
              "too", "now", "always", "every", "all", "there", "here", "target", "one", "anymore",
              # never an old value: prepositions and other stopwords (G3-U: "not in utils/" took "in")
              "in", "on", "at", "to", "for", "from", "before", "after", "until", "with", "by", "of", "into", "onto",
              "over", "under", "and", "or", "but", "if", "when", "then", "than", "that", "these", "those", "there",
              "yet", "ever", "never", "more", "less", "much", "very", "well", "even", "also", "still", "today",
              "tomorrow", "friday", "monday", "tuesday", "wednesday", "thursday", "saturday", "sunday", "week",
              "weeks", "month", "soon", "later", "later.", "sure", "needed", "used", "done", "ready", "working"}


def old_values(words):
    """The values a correction names as old: "not yarn", "instead of fra-1", "no longer npm",
    "the fra-1 target was removed". Only these can make an older record or line out of date, so a
    record that merely shares a word with the correction (say "pre-commit") is left alone."""
    found = []
    for form in OLD_FORMS:
        for value in form.findall(words or ""):
            value = value.strip(".,;:`'\"()")
            if len(value) >= 3 and value.lower().strip(".") not in NOT_VALUES and value not in found:
                found.append(value)
    return found


def without_values(body, old):
    """The body with the old values taken out: a "not X" / "instead of X" / "no longer X" phrase is cut,
    and a sentence that still names an old value is dropped. A replaced value lives only in the history
    record. Never empties the body."""
    if not old:
        return body
    sentences, kept = re.split(r"(?<=[.!?])\s+", body.strip()), []
    for sentence in sentences:
        for value in old:
            v = re.escape(value)
            item = rf"`?'?{v}`?'?(?![\w-])"
            # one item of a negated list: "not yarn or npm" -> "not npm"; "not npm or yarn" -> "not npm"
            sentence = re.sub(rf"\b(not|instead of|no longer|rather than)\s+{item}\s+(?:or|nor|and)\s+", r"\1 ", sentence, flags=re.I)
            sentence = re.sub(rf"(\b(?:not|instead of|no longer|rather than)\s+[\w`'.:/-]+)\s*,?\s+(?:or|nor|and)\s+{item}", r"\1", sentence, flags=re.I)
            sentence = re.sub(rf"\s*([,;(])?\s*\b(?:not|instead of|no longer|rather than)\s+{item}(?(1)\s*[,)]?)\)?", "", sentence, flags=re.I)
        if not any(holds(sentence, value) for value in old):
            kept.append(sentence)
    return " ".join(kept).strip() or body


def without_value_words(text, old):
    """A reason with each old value swapped for "the previous one", so it keeps its meaning without
    naming the replaced value ("fra-1 was removed" -> "the previous one was removed")."""
    for value in old:
        text = re.sub(rf"(?:\bthe\s+)?(?<![\w-]){re.escape(value)}(?![\w-])(?:\s+(?:target|value|setting|one))?",
                      "the previous one", text, flags=re.I)
    return text


def holds(text, value):
    return re.search(rf"(?<![\w-]){re.escape(value)}(?![\w-])", text, re.I) is not None


def contradicts(text, words):
    """True if text holds a value the correction names as old, and not all of its new values."""
    old = old_values(words)
    new = [v for v in values(words) if v not in old and not any(holds(v, o) for o in old)]
    text = cut_negated(text, old)  # "use pnpm, not yarn" doesn't hold yarn
    if not new:  # a correction in plain words ("we're on pnpm now, not yarn"): the old word is enough
        return any(holds(text, o) for o in old)
    return any(holds(text, o) for o in old) and not all(holds(text, n) for n in new)


def cut_negated(text, old):
    """The text without "not X" / "instead of X" / "no longer X" / "rather than X" phrases for these values."""
    for value in old:
        text = re.sub(rf"\s*[,;(]?\s*\b(?:not|instead of|no longer|rather than)\s+`?'?{re.escape(value)}`?'?\)?(?![\w-])",
                      "", text, flags=re.I)
    return text


def contradicted_line(person_lines, words):
    """(line number, line) of the person's CLAUDE.md line that a correction contradicts, or None."""
    if not CORRECTION.search(words or ""):
        return None
    for number, line in person_lines:
        if not line.lstrip().startswith("#") and contradicts(line, words):
            return number, line.strip()
    return None


def contradicted_records(project, words):
    """Active records a correction contradicts."""
    if not CORRECTION.search(words or ""):
        return []
    return [r for r in ledger.records(project) if ledger.is_active(r) and contradicts(r["body"], words)]


def replace_contradicted(project, new_path, words, skip=()):
    """Mark older active records that a correction contradicts as replaced by the new record.
    Returns the ids it marked."""
    if not CORRECTION.search(words or ""):
        return []
    marked = []
    for record in ledger.records(project):
        if record["path"] == new_path or record["path"] in skip or not ledger.is_active(record):
            continue
        if contradicts(record["body"], words):
            ledger.replace(record["path"], new_path)
            marked.append(record["id"])
    return marked
