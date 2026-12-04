"""SessionStart: retire expired records and flag stale ones (expire.py), redact the ledger, and
regenerate what Claude reads from it.

When records stop applying, it says so in this session: Claude Code loads CLAUDE.md before this hook
runs, so the copy Claude has may still show them. After compaction (source "compact"), it also injects a capped digest of the active records: the
CLAUDE.md section is loaded again by Claude Code, but a scoped rule otherwise survives only as a
paraphrase in the summary.
"""
import json

import expire
import ledger
import serve


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    changed = expire.check(project)
    for record_id, status in changed:
        ledger.log(project, "expire.jsonl", {"time": ledger.today(), "record": record_id, "status": status})
    records = serve.regenerate(project)
    notes = []
    if changed:
        # Claude Code has already loaded CLAUDE.md by the time this hook runs, so say so in this session.
        by_id = {r["id"]: r for r in records}
        lines = [f"- {serve.line_for(by_id[i])[2:][:160]} -> {status}" for i, status in changed if i in by_id]
        notes.append("never-say-it-twice: these kept memories stopped applying at the start of this session. "
                     "They are no longer in force, even if the CLAUDE.md loaded for this session still shows them:\n"
                     + "\n".join(lines[:10]))
    if data.get("source") == "compact":
        digest = serve.compact_digest(records)
        if digest:
            notes.append("never-say-it-twice: kept memory for this project, after compaction:\n" + digest)
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": "\n\n".join(notes)}}))


if __name__ == "__main__":
    ledger.safely(main)
