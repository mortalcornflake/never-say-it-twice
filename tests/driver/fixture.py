"""Fixtures and variants: copy a fixture project into a fresh temp folder, with names swapped per try.

A fixture is a folder under tests/fixtures/<name>/ holding a small project, plus two driver files
that are not copied into the project:

  variants.json   which words can change from try to try, e.g.
                    {"tokens":  {"API_DIR": ["api", "server", "backend"]},
                     "secrets": {"SECRET_PAYMENT_KEY": "pay_live_"},
                     "rename":  {"env.fixture": ".env"}}
                  - every {{TOKEN}} in a file's text, file name or folder name becomes one value from its
                    list, picked with a seeded random generator, so a try is reproducible from its seed;
                  - each secret becomes its prefix plus 32 random letters and digits: a fake value, made
                    fresh for every try, so no real-looking key is ever committed in this repo;
                  - "rename" maps a file's name in the fixture to its name in the copy (a fixture can't
                    hold a real .env file, because ./check refuses one in the repo).
  setup.sh        optional; runs inside the copy after the first commit, to make branches and history.

No model is involved: variants come from the lists only.

Run it by hand to look at a variant:
  python3 tests/driver/fixture.py webshop --seed 3 [--out DIR]
"""
import json
import os
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
DRIVER_FILES = {"variants.json", "setup.sh"}
TOKEN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def pick_variant(fixture, seed):
    """Return {TOKEN: value} for this fixture and seed, secrets included."""
    spec = load_spec(fixture)
    rng = random.Random(f"{fixture}:{seed}")
    values = {name: rng.choice(options) for name, options in sorted(spec.get("tokens", {}).items())}
    alphabet = string.ascii_letters + string.digits
    for name, prefix in sorted(spec.get("secrets", {}).items()):
        values[name] = prefix + "".join(rng.choice(alphabet) for _ in range(32))
    return values


def load_spec(fixture):
    path = FIXTURES / fixture / "variants.json"
    return json.loads(path.read_text()) if path.exists() else {}


def fill(text, values):
    """Replace every {{TOKEN}} in text. An unknown token is an error, so typos show up at once."""
    def swap(match):
        if match.group(1) not in values:
            raise KeyError(f"unknown token {{{{{match.group(1)}}}}}")
        return values[match.group(1)]
    return TOKEN.sub(swap, text)


def make_copy(fixture, seed, parent=None):
    """Copy the fixture into a new temp folder as a git repo, and return (project path, values).

    The copy lives under mktemp's folder ($TMPDIR), never in a Claude scratchpad: Claude Code doesn't
    load a project's CLAUDE.md there (found in the day-one checks).
    """
    src = FIXTURES / fixture
    if not src.is_dir():
        raise FileNotFoundError(f"no fixture named {fixture!r} in {FIXTURES}")
    values = pick_variant(fixture, seed)
    renames = load_spec(fixture).get("rename", {})
    root = Path(parent or tempfile.mkdtemp(prefix=f"nsit-{fixture}-"))
    project = root / "project"
    project.mkdir(parents=True)

    for path in sorted(src.rglob("*")):
        rel = path.relative_to(src)
        if rel.parts[0] in DRIVER_FILES or path.name == ".DS_Store":
            continue
        parts = [fill(renames.get(part, part), values) for part in rel.parts]
        target = project.joinpath(*parts)
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.write_text(fill(path.read_text(), values))
        except UnicodeDecodeError:
            shutil.copyfile(path, target)
        shutil.copymode(path, target)

    git(project, "init", "-q", "-b", "main")
    # The person in the scenario, as git sees them, so a memory's "who" has a real answer.
    person = values.get("PERSON", "Fixture")
    git(project, "config", "user.name", person)
    git(project, "config", "user.email", f"{person.lower()}@example.invalid")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "Initial commit")
    setup = src / "setup.sh"
    if setup.exists():
        script = root / "setup.sh"
        script.write_text(fill(setup.read_text(), values))
        subprocess.run(["bash", str(script)], cwd=project, check=True, capture_output=True, text=True,
                       env=GIT_ENV)
    return project, values


def git(project, *args):
    subprocess.run(["git", *args], cwd=project, check=True, capture_output=True, text=True,
                   env=GIT_ENV)


# The environment for git, setup.sh and the shell steps between sessions. Commits take the scenario
# person's name from the copy's own git config (set above), never the real user's identity: no
# GIT_AUTHOR_* or GIT_COMMITTER_* from outside may override it.
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_"))}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Make one variant of a fixture, to look at it.")
    parser.add_argument("fixture")
    parser.add_argument("--seed", default="0")
    parser.add_argument("--out", help="parent folder for the copy (default: a new mktemp folder)")
    args = parser.parse_args()
    project, values = make_copy(args.fixture, args.seed, args.out)
    print(project)
    for name, value in values.items():
        print(f"  {name} = {'[secret]' if name in load_spec(args.fixture).get('secrets', {}) else value}")
    sys.exit(0)
