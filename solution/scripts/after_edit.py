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
    created = (data.get("tool_response") or {}).get("type") == "create" if isinstance(data.get("tool_response"), dict) else False
    files = protect.targets(project, data.get("tool_name"), data.get("tool_input") or {}, include_new=True)
    protect.touch(project, data.get("session_id"), files, created=created)
    if protect.reverting(project, data.get("session_id"), files):
        files = None  # undoing this session's changes at the plugin's request isn't a break
    for record in [] if created or files is None else protect.unique(protect.hits(project, data.get("tool_name"), data.get("tool_input") or {}, landed=True, session=data.get("session_id"))):
        protect.count_break(record)  # the edit landed: on the ladder, that's a break (a new file isn't one)
    path = Path(path) if Path(path).is_absolute() else project / path
    try:
        rel = path.resolve().relative_to(project)
    except ValueError:
        return
    if rel == Path("CLAUDE.md") and data.get("tool_name") in ("Edit", "MultiEdit"):
        persons_line_changed(project, data.get("tool_input") or {})
    if rel.name in ("CLAUDE.md", "CLAUDE.local.md") or rel.parts[:1] == (".claude",):
        redact.redact_file(path, redact.known_secrets(project))  # changes only real secrets
        if rel.parts[:2] == ledger.LEDGER_DIR.parts:
            serve.regenerate(project)


def persons_line_changed(project, tool_input):
    """Claude edited the person's own CLAUDE.md lines (never the plugin's section): records that repeat a
    command or setting from an old line give way to the person's line (design rule 25)."""
    edits = tool_input.get("edits") or [tool_input]
    lines = {t.strip(): n for n, t in ledger.person_lines(project)}
    retired = []
    for edit in edits:
        old, new = edit.get("old_string") or "", edit.get("new_string") or ""
        if old == new or ledger.START in old or ledger.END in old:
            continue
        new_lines = {l.strip() for l in new.splitlines()}
        for line in old.splitlines():
            if line.strip() and line.strip() not in new_lines and not served_line(project, line):
                number = next((n for t, n in lines.items() if t in new_lines), None) or "?"
                retired += ledger.retire_repeating(project, line, number)
    if retired:
        serve.regenerate(project)


def served_line(project, line):
    """True if the line is one the plugin serves in its own section (not the person's)."""
    text = (project / "CLAUDE.md").read_text(errors="replace") if (project / "CLAUDE.md").exists() else ""
    if ledger.START not in text or ledger.END not in text:
        return False
    inside = text.split(ledger.START, 1)[1].split(ledger.END, 1)[0]
    return line.strip() in {l.strip() for l in inside.splitlines()}


if __name__ == "__main__":
    ledger.safely(main)
