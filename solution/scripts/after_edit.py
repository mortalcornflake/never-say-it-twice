"""PostToolUse on Write/Edit: anything written to memory goes through the redaction filter at once
(it changes only real secrets, never the person's ordinary words).

Memory here means CLAUDE.md, CLAUDE.local.md and everything under .claude/. A write to the ledger
also regenerates what Claude reads from it.
"""
from pathlib import Path

import ledger
import protect
import redact
import serve


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    path = (data.get("tool_input") or {}).get("file_path")
    if not path:
        return
    for record in protect.unique(protect.hits(project, data.get("tool_name"), data.get("tool_input") or {})):
        protect.count_break(record)  # the edit landed: on the ladder, that's a break
    path = Path(path) if Path(path).is_absolute() else project / path
    try:
        rel = path.resolve().relative_to(project)
    except ValueError:
        return
    if rel.name in ("CLAUDE.md", "CLAUDE.local.md") or rel.parts[:1] == (".claude",):
        redact.redact_file(path, redact.known_secrets(project))  # changes only real secrets
        if rel.parts[:2] == ledger.LEDGER_DIR.parts:
            serve.regenerate(project)


if __name__ == "__main__":
    ledger.safely(main)
