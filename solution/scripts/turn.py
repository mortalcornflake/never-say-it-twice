"""The current turn, read from the transcript Claude Code gives every hook (`transcript_path`): Claude's
texts since the person's last message. A retire block Claude writes mid-turn takes effect at once, not
only when its final reply ends (gate 050426Z: the retry after a mid-turn retire was denied again).
"""
import json
import re
from pathlib import Path

import ledger


def texts(data):
    """Claude's texts in this turn, oldest first; [] if there's no transcript."""
    path = (data or {}).get("transcript_path")
    if not path or not Path(path).is_file():
        return []
    entries = []
    for line in Path(path).read_text(errors="replace").splitlines():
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
    outside = ledger.FENCE.sub("", text)
    for match in re.finditer(r"\bretire:\s*`?([\w.-]+?)`?(?:\.md)?(?=[\s,;]|$)(?:\s+why:\s*([^\n]+))?", outside):
        record_id = match.group(1)
        if (Path(project) / ledger.LEDGER_DIR / f"{record_id}.md").exists():
            found.append(f"retire: {record_id}\nwhy: {(match.group(2) or 'its condition has happened').strip()}")
    return found
