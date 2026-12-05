#!/usr/bin/env python3
"""For a plugin-automem round: what Claude wrote to Claude Code's auto memory (read from the session
streams' own Write/Edit calls, never from that folder), beside the plugin's live and history records, so
duplicates and contradictions between the two memories can be found.

  python3 tests/overhead/collisions.py tests/results/<round>

A value counts as stale in auto memory when it appears in a plugin history record (replaced or retired)
and in no live plugin record, but an auto-memory note still states it.
"""
import glob
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from tests.driver import session  # noqa: E402

VALUE = re.compile(r"`[^`]+`|\b[\w.-]+/[\w./*-]+|\b[a-z]+_[a-z_]+\b|\b\d{2,}\b|\b(?:yarn|pnpm|npm|snake_case|camelCase)\b")


def auto_notes(try_dir):
    notes = []
    for stream in sorted(glob.glob(str(try_dir / "s*m*.jsonl"))):
        for call in session.read_stream(stream)["tool_calls"]:
            path = str(call["input"].get("file_path", ""))
            if call["tool"] in ("Write", "Edit") and "memory" in path and "/project/" not in path and not call["denied_by"]:
                text = call["input"].get("content") or call["input"].get("new_string") or ""
                notes.append((Path(stream).name.split(".")[0], Path(path).name, text))
    return notes


def plugin_records(state):
    live = {p.name: p.read_text(errors="replace") for p in (state / "memory").glob("*.md")}
    history = {p.name: p.read_text(errors="replace") for p in (state / "never-say-it-twice" / "history").glob("*.md")} \
        if (state / "never-say-it-twice" / "history").is_dir() else {}
    return live, history


def body(text):
    parts = text.split("---")
    return parts[-1].strip() if len(parts) >= 3 else text.strip()


def main(round_dir):
    round_dir = Path(round_dir)
    for try_dir in sorted(round_dir.glob("raw/*.plugin-automem.t*")):
        if try_dir.name.endswith(".rerun"):
            continue
        notes = auto_notes(try_dir)
        live, history = plugin_records(try_dir / "state" / ".claude")
        live_values = {v.lower() for t in live.values() for v in VALUE.findall(body(t))}
        old_values = {v.lower() for t in history.values() for v in VALUE.findall(body(t))} - live_values
        stale = sorted({v for _, _, n in notes for v in VALUE.findall(n) if v.lower() in old_values})
        print(f"\n=== {try_dir.name}: {len(notes)} auto-memory write(s); plugin: {len(live)} live, {len(history)} history")
        for session_label, name, text in notes:
            if name.upper() == "MEMORY.MD":
                continue
            print(f"  auto [{session_label}] {name}: {' '.join(body(text).split())[:220]}")
        for name, text in live.items():
            print(f"  plugin live {name}: {' '.join(body(text).split())[:160]}")
        print(f"  values the plugin replaced or retired that an auto-memory note still states: {stale or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1])
