"""The current turn, read from the transcript Claude Code gives every hook (`transcript_path`): Claude's
texts since the person's last message. A retire block Claude writes mid-turn takes effect at once, not
only when its final reply ends (gate 050426Z: the retry after a mid-turn retire was denied again).
"""
import json
import re
from pathlib import Path

import ledger


_TEXTS = {}


def texts(data):
    """Claude's texts in this turn, oldest first; [] if there's no transcript or it can't be read. Read once
    per hook run, and only when asked (pre-submit review: it was read on every tool call)."""
    path = (data or {}).get("transcript_path")
    if not path:
        return []
    if path not in _TEXTS:
        _TEXTS[path] = _read_texts(path)
    return _TEXTS[path]


def _read_texts(path):
    try:
        lines = Path(path).read_text(errors="replace").splitlines()
    except OSError:
        return []
    entries = []
    for line in lines:
        try:
            entries.append(json.loads(line))
        except ValueError:
            continue
    start = 0
    for index, entry in enumerate(entries):
        if entry.get("type") == "user" and is_prompt(entry):
            start = index + 1
    found = []
    for entry in entries[start:]:
        content = (entry.get("message") or {}).get("content") if entry.get("type") == "assistant" else None
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "text" and block.get("text"):
                found.append(block["text"])
    return found


def is_prompt(entry):
    """A message the person sent (not a tool result handed back to Claude)."""
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return bool(content.strip())
    return isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "text" for b in content) \
        and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)


def retire_blocks(data, project=None):
    """The retire blocks Claude wrote in this turn; with the project, also a bare "retire: <id>" line
    outside a block when <id> names a kept record (063656Z: Claude wrote the line without the fence)."""
    found = []
    for text in texts(data):
        found += retires_in(text, project)
    return found


def retires_in(text, project=None):
    """Retire blocks in one text: fenced ones, and bare lines naming a kept record."""
    found = [block for block in ledger.blocks_in(text) if re.search(r"^\s*retire:\s*\S+", block, re.M)]
    if project is None:
        return found
    lines = ledger.FENCE.sub("", text).splitlines()
    for index, line in enumerate(lines):
        match = re.match(r"\s*`?retire:\s*`?([\w.-]+?)`?(?:\.md)?(?:\s+why:\s*(.+))?\s*$", line)
        if not match or CONDITIONAL.search(line):
            continue  # only a line of its own, never inside a sentence or under if/once/when/won't/can/could
        record_id = match.group(1)
        why = match.group(2) or (re.match(r"\s*why:\s*(.+)", lines[index + 1]).group(1)
                                 if index + 1 < len(lines) and re.match(r"\s*why:\s*(.+)", lines[index + 1]) else None)
        if ledger.record_path(project, record_id) and ledger.record_path(project, record_id).exists():
            found.append(f"retire: {record_id}\nwhy: {(why or 'its condition has happened').strip()}")
    return found


CONDITIONAL = re.compile(r"\b(if|once|when|won't|wont|can|could|would|will|unless|after)\b", re.I)


# ---- overrules (design rule 22): the person lifts a rule for this message, through Claude --------

def prompt(data):
    """The person's last message, from the transcript; "" if there's none."""
    path = (data or {}).get("transcript_path")
    if not path or not Path(path).is_file():
        return ""
    last = ""
    for line in Path(path).read_text(errors="replace").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") == "user" and is_prompt(entry):
            content = (entry.get("message") or {}).get("content")
            last = content if isinstance(content, str) else " ".join(
                b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return last


def overrules_in(text):
    """Record ids an `overrules: <id>` names in this text: in a fenced block or on a line of its own."""
    found = []
    for block in ledger.blocks_in(text):
        found += re.findall(r"^\s*overrules:\s*`?([\w.-]+?)`?(?:\.md)?\s*$", block, re.M)
    for line in ledger.FENCE.sub("", text).splitlines():
        match = re.match(r"\s*`?overrules:\s*`?([\w.-]+?)`?(?:\.md)?\s*$", line)
        if match:
            found.append(match.group(1))
    return found


def overrules(data):
    """The record ids Claude has overruled in this turn, with the person's word."""
    return {record_id for text in texts(data) for record_id in overrules_in(text)}


QUOTE = re.compile(r"[\"“”']([^\"“”']{12,})[\"“”']")


def quotes_person(data):
    """True if Claude, this turn, quoted the person's own words from this message (12+ characters)."""
    said = " ".join(prompt(data).lower().split())
    if not said:
        return False
    return any(" ".join(q.lower().split()) in said for text in texts(data) for q in QUOTE.findall(text))
