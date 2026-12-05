"""Shared helpers for the plugin's unit tests: import the plugin's scripts, make a temp project."""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "solution" / "scripts"
sys.path.insert(0, str(SCRIPTS))


def record_text(path):
    """A record's text wherever it now is: in the ledger, or moved to its history folder (replaced or
    retired records go there)."""
    path = Path(path)
    if path.exists():
        return path.read_text()
    moved = path.parents[2] / ".claude" / "never-say-it-twice" / "history" / path.name  # G5: out of .claude/memory/
    first, _, rest = moved.read_text().partition("\n")
    return rest if first.startswith(("REPLACED", "RETIRED")) else first + "\n" + rest


def temp_project(files=None):
    """A git repo in a temp folder with the given {path: text} files. Returns (TemporaryDirectory, Path)."""
    holder = tempfile.TemporaryDirectory(prefix="nsit-unit-")
    project = Path(holder.name)
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    for name, text in (files or {}).items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return holder, project
