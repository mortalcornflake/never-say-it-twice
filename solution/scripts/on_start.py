"""SessionStart: redact the ledger and regenerate what Claude reads from it.

After compaction (source "compact"), it also injects a capped digest of the active records: the
CLAUDE.md section is loaded again by Claude Code, but a scoped rule otherwise survives only as a
paraphrase in the summary.
"""
import json

import ledger
import serve


def main():
    data = ledger.read_input()
    project = ledger.project_dir(data)
    records = serve.regenerate(project)
    if data.get("source") == "compact":
        digest = serve.compact_digest(records)
        if digest:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": "never-say-it-twice: kept memory for this project, after compaction:\n" + digest}}))


if __name__ == "__main__":
    ledger.safely(main)
