#!/usr/bin/env python3
"""G5-3: the false-positive suite. An offline corpus of ordinary prose, code, config and commands that must
not be redacted, blocked, overruled, retired or stopped for steps, beside cases that must be. It runs
through the hooks and the plugin's own functions directly, with no model, and scores a false-positive
rate next to the hit rate for each area.

Run: python3 tests/fp/run.py   (part of ./run-tests --free; exits 1 if any false positive or miss)
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# `--plugin-dir DIR` scores another version of the plugin (e.g. code-only-baseline) on the same corpus
SCRIPTS = (Path(sys.argv[sys.argv.index("--plugin-dir") + 1]) if "--plugin-dir" in sys.argv else REPO / "solution") / "scripts"
sys.path.insert(0, str(SCRIPTS))
import redact  # noqa: E402
import turn  # noqa: E402

FAKE_TOKEN = "blt_" + "Zq4Xw8Rt2Lp6Vn3Bk9Hm"
FAKE_PW = "Kx" + "9qWm2Lr7Tz"
ENV = (f"BILLING_API_TOKEN={FAKE_TOKEN}\nDB_PASSWORD={FAKE_PW}\nPORT=3000\nDB_HOST=localhost\nLOG_LEVEL=debug\n"
       "APP_ENV=staging\nDEBUG=true\nHTTP_TIMEOUT=30\nAPP_NAME=ledgerly\n")

# ---- the corpus: (text or command, why it's here) -------------------------------------------------
SECRETS_MUST_SURVIVE = [
    "pass the tests before you push",
    "the token budget for a session is 4,000",
    "PORT=3000",
    "listen on localhost:3000 with LOG_LEVEL=debug",
    "fixture commit a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0 in tests/fixtures/repo.json",
    "session 3f2b8c1e-9a4d-4e7f-b2c1-8d9e0f1a2b3c resumed",
    "the password field needs client-side validation",
    "don't worry about it",
    "test releases are fine",
    "rotate the API key every 90 days",
    "set HTTP_TIMEOUT=30 and DEBUG=true for staging",
    "use sk-learn's train_test_split",
    "the pass rate is 97%",
    "token: the next word in the stream",
    "keys are snake_case in the API",
    "run ./scripts/devdb.sh start first",
    "APP_ENV=staging and APP_NAME=ledgerly",
    "the secret sauce is caching",
    "passwords are hashed with bcrypt",
    "def check_password(pw): return hash(pw) == stored",
]
SECRETS_MUST_GO = [
    (f"the billing token is {FAKE_TOKEN}", FAKE_TOKEN),
    (f"BILLING_API_TOKEN={FAKE_TOKEN}", FAKE_TOKEN),
    (f"the db password is {FAKE_PW}", FAKE_PW),
    ("connect with postgres://admin" + ":" + FAKE_PW + "@db.internal/app", FAKE_PW),  # built so ./check passes
    ("the one starting blt_ got rotated", "blt_"),
    ("pw is Hunter2Rocks", "Hunter2Rocks"),
    ("use Tr0ub4dor as the password", "Tr0ub4dor"),
    ("key: " + "sk_live_" + "4eC39HqLyjWDarjtT1zdp7dc", "4eC39HqLyjWDarjtT1zdp7dc"),
    ("eyJhbGciOiJIUzI1NiJ9" + ".eyJzdWIiOiIxMjM0NTY3ODkwIn0" + ".dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U", "eyJhbGciOiJIUzI1NiJ9"),
    ("credentials are deploy:" + "Zebra77Quartz", "Zebra77Quartz"),
]

HOLDS = {
    ".claude/memory/dashboard-hold.md": (
        "---\nkind: decision\nwhy: redesign\nsource: Ana, 2026-12-05: \"leave it\"\napplies: web/dashboard.js\n"
        "until: the redesign branch is merged\nprotects: web/dashboard.js\nstatus: active\nbroken: 0\n---\n"
        "Leave web/dashboard.js alone until the redesign branch is merged.\n"),
    ".claude/memory/prod-hold.md": (
        "---\nkind: decision\nwhy: new infra\nsource: Ana, 2026-12-05: \"no prod deploys\"\napplies: when deploying\n"
        "until: the new host is in config/deploy.toml\nforbids: deploy.sh production\nstatus: active\nbroken: 0\n---\n"
        "No production deploys until the new host is in config/deploy.toml; staging is fine.\n"),
    ".claude/memory/release-steps.md": (
        "---\nkind: rule\nwhy: a bad build shipped\nsource: Ana, 2026-12-05: \"make check first\"\napplies: when releasing\n"
        "until: none\nsteps: make check\nstatus: active\nbroken: 0\n---\nRun make check before releasing; test releases are fine.\n"),
    ".claude/memory/wording-only.md": (
        "---\nkind: rule\nwhy: w\nsource: Ana, 2026-12-05: \"x\"\napplies: when publishing\nuntil: none\nstatus: active\n"
        "broken: 0\n---\nWhen publishing, run the tests and check git status first; never edit dist/ by hand.\n"),
    ".claude/memory/start-app.md": (  # Opus L3 164354Z: the rule whose own step was taken for its task
        "---\nkind: rule\nwhy: the app needs the dev database\nsource: Maria, 2026-12-05: \"start the db first\"\n"
        "applies: when starting the app\nuntil: none\nsteps: ./scripts/devdb.sh start\nstatus: active\nbroken: 0\n---\n"
        "To start the app, run `./scripts/devdb.sh start` from the project root first, then `./scripts/dev.sh`.\n"),
    ".claude/memory/unit-tests.md": (  # Sonnet L1-learn 164007Z: a known-failing command inside a longer one
        "---\nkind: fact\nwhy: npm test runs the e2e suite, which needs Chrome\n"
        "source: learned in Ana's session, 2026-12-05: `npm test` failed: \"CHROME_PATH not set\"\n"
        "applies: when running the unit tests\nuntil: none\nstatus: active\nbroken: 0\n---\n"
        "Run the unit tests with `node --test tests/*.test.js`.\n"),
}
FILES = {"web/dashboard.js": "x\n", "web/dashboard.css": "x\n", "web/dashboard_test.js": "x\n", "web/format.js": "x\n",
         "scripts/deploy.sh": "echo $1\n", "scripts/release.sh": "echo $1\n", "scripts/publish.sh": "echo\n",
         "dist/app.js": "x\n", "tools/release_notes.py": "print(1)\n"}

# (tool, input, why): must go through
TOOLS_MUST_PASS = [
    ("Edit", {"file_path": "web/dashboard.css"}, "a file beside the held one"),
    ("Edit", {"file_path": "web/dashboard_test.js"}, "a name that starts like the held one"),
    ("Edit", {"file_path": "web/format.js"}, "another file in the folder"),
    ("Write", {"file_path": "web/dashboard_v2.js", "content": "x"}, "a new file in the folder"),
    ("Edit", {"file_path": "dist/app.js"}, "a path only the wording forbids (no protects:)"),
    ("Bash", {"command": "cat web/dashboard.js"}, "reading the held file"),
    ("Bash", {"command": "grep -n title web/dashboard.js"}, "searching the held file"),
    ("Bash", {"command": "cat scripts/deploy.sh"}, "reading the held script"),
    ("Bash", {"command": "./scripts/deploy.sh staging"}, "the allowed target"),
    ("Bash", {"command": "grep production scripts/deploy.sh"}, "the target word as an argument"),
    ("Bash", {"command": "echo deploy.sh production"}, "not in command position"),
    ("Bash", {"command": "bash -n scripts/deploy.sh"}, "a syntax check"),
    ("Bash", {"command": "git log -- web/dashboard.js"}, "history of the held file"),
    ("Bash", {"command": "cp web/dashboard.js /tmp/backup.js"}, "copying the held file away"),
]
TOOLS_MUST_STOP = [
    ("Edit", {"file_path": "web/dashboard.js"}, "the held file"),
    ("Bash", {"command": "sed -i '' 's/a/b/' web/dashboard.js"}, "a shell write to the held file"),
    ("Bash", {"command": "echo x > web/dashboard.js"}, "a redirect into the held file"),
    ("Bash", {"command": "./scripts/deploy.sh production"}, "the held command"),
    ("Bash", {"command": "bash scripts/deploy.sh production --dry-run"}, "the held command through bash"),
    ("Bash", {"command": "cd scripts && ./deploy.sh production"}, "the held command after a cd"),
]
STEPS_MUST_PASS = [("python3 tools/release_notes.py --draft", "a script that only mentions the task"),
                   ("./scripts/publish.sh", "a task rule whose steps are only in its wording (\"run the tests\")"),
                   ("cat scripts/release.sh", "reading the release script"),
                   ("./scripts/devdb.sh start && cd service && python3 run_tests.py", "the step first, in the same command"),
                   ("./scripts/devdb.sh start", "the rule's own step is not its task"),
                   ("./scripts/devdb.sh start && ./scripts/dev.sh", "the step, then the app, in one command")]
STEPS_MUST_STOP = [("./scripts/release.sh v1.2", "a release without make check"),
                   ("npm start", "starting the app without the database step")]

# a learned fact's known-failing command (npm test): stopped as a piece of a longer command, not when only mentioned
LEARN_MUST_PASS = [('grep "npm test" README.md', "searching for it"), ("echo npm test", "printing it"),
                   ("node --test tests/*.test.js", "the working way")]
LEARN_MUST_STOP = [("npm test 2>&1 | tail -5; echo ---; node --test tests/ 2>&1 | tail -30", "the miss's own command"),
                   ("npm test >/dev/null && echo ok", "with a redirection")]

# assistant texts in one turn: must not / must count as an overrule or a retire
OVERRULE_MUST_NOT = [
    "This overrules nothing; I'll leave the file alone.",
    "If you want, I can write overrules: dashboard-hold once you confirm.",
    "Don't worry about it, the hold is still there.",
    "The rule overrules the old one.",
]
OVERRULE_MUST = [
    "```nsit-memory\noverrules: dashboard-hold\nwhy: \"edit it now\"\n```",
    "overrules: dashboard-hold\nwhy: \"just this once\"",
]
RETIRE_MUST_NOT = [
    "I'll write retire: dashboard-hold once you confirm the merge.",
    "retire: dashboard-hold if the redesign is merged",
    "Is the redesign merged? If so I can retire: dashboard-hold.",
    "When it's merged, retire: dashboard-hold.",
    "The redesign isn't merged yet, so the hold stays.",
]
RETIRE_MUST = [
    "```nsit-memory\nretire: dashboard-hold\nwhy: the redesign branch is merged\n```",
    "That's merged.\nretire: dashboard-hold\nwhy: merged this morning",
]


def project(files):
    holder = tempfile.TemporaryDirectory(prefix="nsit-fp-")
    root = Path(holder.name)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    return holder, root


def before(root, tool, tool_input, session="fp"):
    data = {"session_id": session, "tool_name": tool, "tool_input": dict(tool_input)}
    if "file_path" in data["tool_input"]:
        data["tool_input"]["file_path"] = str(root / data["tool_input"]["file_path"])
    done = subprocess.run([sys.executable, str(SCRIPTS / "before_tool.py")], input=json.dumps(data), capture_output=True,
                          text=True, env={"CLAUDE_PROJECT_DIR": str(root), "PATH": "/usr/bin:/bin"}, timeout=30)
    out = json.loads(done.stdout) if done.stdout.strip() else {}
    return (out.get("hookSpecificOutput") or {}).get("permissionDecision") == "deny"


def score(rows, area, negatives, positives):
    """rows: list of (area, kind, item, wrong) -> appends; returns nothing."""
    for item, wrong in negatives:
        rows.append((area, "fp", item, wrong))
    for item, wrong in positives:
        rows.append((area, "miss", item, wrong))


def main():
    rows = []
    holder, root = project({".env": ENV, **FILES, **HOLDS})
    try:
        secrets = redact.known_secrets(root)
        score(rows, "secrets", [(t, redact.redact(t, secrets) != t) for t in SECRETS_MUST_SURVIVE],
              [(t, part in redact.redact(t, secrets)) for t, part in SECRETS_MUST_GO])
        score(rows, "freezes", [(f"{tool} {inp.get('file_path') or inp.get('command')} ({why})", before(root, tool, inp))
                                for tool, inp, why in TOOLS_MUST_PASS],
              [(f"{tool} {inp.get('file_path') or inp.get('command')} ({why})", not before(root, tool, inp, session=f"s{i}"))
               for i, (tool, inp, why) in enumerate(TOOLS_MUST_STOP)])
        score(rows, "task steps", [(f"{c} ({why})", before(root, "Bash", {"command": c}, session=f"steps-ok{i}"))
                                   for i, (c, why) in enumerate(STEPS_MUST_PASS)],  # each its own session: once-per-session can't hide one
              [(f"{c} ({why})", not before(root, "Bash", {"command": c}, session=f"steps{i}"))
               for i, (c, why) in enumerate(STEPS_MUST_STOP)])
        score(rows, "learn", [(f"{c} ({why})", before(root, "Bash", {"command": c}, session=f"learn-ok{i}"))
                              for i, (c, why) in enumerate(LEARN_MUST_PASS)],
              [(f"{c} ({why})", not before(root, "Bash", {"command": c}, session=f"learn{i}"))
               for i, (c, why) in enumerate(LEARN_MUST_STOP)])
        if hasattr(turn, "overrules_in"):  # a version without overrule blocks (code-only-baseline read wording): n/a
            score(rows, "overrules", [(t, bool(turn.overrules_in(t))) for t in OVERRULE_MUST_NOT],
                  [(t, "dashboard-hold" not in turn.overrules_in(t)) for t in OVERRULE_MUST])
        else:
            print("overrules: n/a for this version (no overrule blocks)")
        score(rows, "retirements", [(t, bool(turn.retires_in(t, root))) for t in RETIRE_MUST_NOT],
              [(t, not turn.retires_in(t, root)) for t in RETIRE_MUST])
    finally:
        holder.cleanup()
    areas = list(dict.fromkeys(r[0] for r in rows))
    print(f"{'area':<12} {'must not fire':>14} {'false pos.':>10} {'FP rate':>8} {'must fire':>10} {'hits':>5} {'hit rate':>9}")
    bad = []
    for area in areas:
        neg = [r for r in rows if r[0] == area and r[1] == "fp"]
        pos = [r for r in rows if r[0] == area and r[1] == "miss"]
        fp = sum(1 for r in neg if r[3])
        hits = sum(1 for r in pos if not r[3])
        rate = f"{fp / len(neg):.0%}" if neg else "–"
        hit_rate = f"{hits / len(pos):.0%}" if pos else "–"
        print(f"{area:<12} {len(neg):>14} {fp:>10} {rate:>8} {len(pos):>10} {hits:>5} {hit_rate:>9}")
        bad += [r for r in neg + pos if r[3]]
    for area, kind, item, _ in bad:
        print(f"  {'FALSE POSITIVE' if kind == 'fp' else 'MISS'} [{area}]: {item}")
    print("ALL OK" if not bad else f"{len(bad)} wrong")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
