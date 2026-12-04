"""Shared helpers for the plugin's unit tests: import the plugin's scripts, make a temp project."""
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "solution" / "scripts"
sys.path.insert(0, str(SCRIPTS))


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
