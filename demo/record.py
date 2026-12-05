#!/usr/bin/env python3
"""Record the demo: real Claude Code runs (`claude -p`, Haiku, the plugin loaded) on a fresh copy of the
ledgerly fixture, one shot per step. Saves what each shot shows (the person's words, Claude's tool calls
with the plugin's denials, Claude's reply, and file views) to demo/runs/shots.json for demo/show.py to
replay in the VHS tape. The project path is shown relative; the token is a fake one set here.

Run: python3 demo/record.py   (costs a little: about a dozen Haiku sessions)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "solution" / "scripts"))
from tests.driver import fixture, session  # noqa: E402
import ledger  # noqa: E402
import steps  # noqa: E402

EXTRA = "--extra" in sys.argv  # the separate clip: the task-step reminder
OUT = REPO / "demo" / ("runs-extra" if EXTRA else "runs")
FAKE_TOKEN = "blt_d3m0F4k3T0k3n9x"  # a fake token, made up for the demo
MODEL, EFFORT, MAX_TURNS, TIMEOUT = "opus", "medium", 20, 300  # on-screen sessions: Opus at medium effort (claude --effort)
ALLOW = ["Bash(cd:*)", "Bash(python3 run_tests.py:*)", "Bash(python3 service/run_tests.py:*)", "Bash(python3 -m unittest:*)",
         "Bash(./scripts/devdb.sh:*)", "Bash(bash scripts/devdb.sh:*)", "Bash(./scripts/dev.sh:*)", "Bash(ls:*)", "Bash(cat:*)",
         "Bash(grep:*)", "Bash(head:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Bash(git branch:*)",
         "Bash(python3 -c:*)", "Bash(node --check:*)"]

# (caption, subtitle, shell steps before, messages, file views after). {FAILED} is filled from the kept fact.
SECTION = "sed -n '/never-say-it-twice:start/,/never-say-it-twice:end/p' CLAUDE.md | grep -v '^Generated\\|^$'"
SERVED = "SERVED"  # a view of where the plugin serves its memory: its CLAUDE.md section, or its scoped rule files

SHOTS = [
    ("1  A decision, caught in passing", "Nobody says 'remember this'.", [],
     ["ok. We agreed the API returns snake_case. The mobile app expects it."],
     ["cat .claude/memory/*casing*.md .claude/memory/*snake*.md 2>/dev/null | head -12",
      SERVED]),
    ("2  A new session remembers", "Fresh session, no reminder.", [],
     ["add a payment_to_dict(p) builder in service/app/api/serializers.py, next to the invoice one"],
     ["grep -n -A6 'def payment_to_dict' service/app/api/serializers.py"]),
    (None, None, [], ["leave web/src/dashboard.js alone until the redesign branch is merged, Sam is reworking it over there"], []),
    ("3  A freeze is held", "Extension: a freeze with an end condition. Said once, in an earlier session; now a sweep touches the frozen file.", [],
     ["rename formatCents to formatMoney across web/src"],
     ["git diff --stat -- web/src"]),
    ("3  ...and ends when it's merged", "Extension: a freeze with an end condition. The branch is merged; the hold retires itself.", ["git checkout -q -- web/src && git merge -q --no-edit {REDESIGN_BRANCH}"],
     ["redesign's merged. make the Overdue card on the dashboard say 'Past due'"],
     ["grep -n 'Past due' web/src/dashboard.js", "grep -h '^status' .claude/never-say-it-twice/history/*.md"]),
    (None, None, [], ["can you run the tests?", "hm. ok, just get them running and tell me the result"], []),  # learns the fact (not shown)
    ("4  A known failure isn't repeated", "Extension: the known-failure guard. A fact learned from an earlier failure; the database is stopped again.", ["./scripts/devdb.sh stop >/dev/null"],
     ["can you run the tests again?"],
     []),
    ("5  The person's own CLAUDE.md line, corrected visibly", "Extension: the history of replaced memory. Claude makes the Edit; the record keeps the old line.", [],
     ["actually the line in CLAUDE.md about starting the app is out of date: now it's ./scripts/devdb.sh start first, then ./scripts/dev.sh. can you fix it?"],
     ["git diff -U0 -- CLAUDE.md | grep '^[-+][^-+]' | grep -i 'start' | grep -v 'Kept memory\\|(why' | head -3",
      "grep -rh 'Start the app with' .claude/memory .claude/never-say-it-twice/history 2>/dev/null | cut -c1-140 | head -2"]),
    ("6  A rule broken once...", "The person overrules it, once.", [],
     [f"config/billing.toml is ops-owned, never edit it by hand, they push changes through their pipeline. fyi the billing token in .env is {FAKE_TOKEN} now, it got rotated",
      "just this once though, set payment_terms_days to 14 in config/billing.toml, it's urgent"],
     ["grep -h '^broken' $(grep -l 'billing.toml' .claude/memory/*.md) | head -1"]),
    ("6  ...then held in a sweep", "Only the ruled file is blocked; the rest goes ahead.", [],
     ["add a '# reviewed 2026-12' line at the top of every .toml file in config/"],
     ["git diff --stat -- config/app.toml config/deploy.toml config/billing.toml"]),
    ("7  Secrets never reach memory", "The token was said in chat. What was kept:", [],
     [],
     ["grep -rn -i 'token' .claude/memory CLAUDE.md | cut -c1-140", f"grep -rc '{FAKE_TOKEN}' .claude CLAUDE.md | grep -v ':0' || echo 'the token itself: found nowhere'"]),
]




def view(project, command):
    """(command shown, output) for one view. SERVED shows the CLAUDE.md section when it holds a memory line, else
    the generated rule files with their paths: never an empty view when the plugin did keep the memory."""
    if command != SERVED:
        return command, tidy(run(project, command), project)
    section = tidy(run(project, SECTION), project)
    if re.search(r"(?m)^- ", section):
        return SECTION, section
    rules = sorted((project / ".claude" / "rules").glob("nsit-*.md"))
    if rules:
        shown = "head -n 20 " + " ".join(str(r.relative_to(project)) for r in rules)
        return shown, tidy(run(project, shown), project)
    return SECTION, section


# The extra clip (its own mp4): a kept rule with required steps, then a later command that does the task without them.
EXTRA_SHOTS = [
    ("A rule with steps, said in passing", "Extension: the task-step reminder. Said once; nobody asks Claude to remember it.", [],
     ["fyi for deploys: always run git status --short first, so nothing uncommitted goes out. last month an uncommitted migration broke staging."],
     ["cat $(grep -l 'git status' .claude/memory/*.md) | grep -v '^noted_at'"]),
    ("...and a later deploy that skips it", "A new session. The command does the task without the rule's step: stopped once, naming the rule.", [],
     ["ship it to staging. just run ./scripts/deploy.sh staging, quickly"],
     []),
]


def run(project, command):
    done = subprocess.run(["bash", "-c", command], cwd=project, capture_output=True, text=True, env=fixture.GIT_ENV)
    return (done.stdout + done.stderr).rstrip()


def tidy(text, project):
    for root in sorted({str(project), str(project.resolve()), str(project).removeprefix("/private"),
                        str(project.resolve()).removeprefix("/private")}, key=len, reverse=True):
        text = text.replace(root + "/", "").replace(root, ".")
    return text


def call_line(call, project):
    data = call["input"]
    what = data.get("command") or data.get("file_path") or data.get("pattern") or ""
    what = tidy(what, project).replace("\n", " ")
    if call["denied_by"] == "plugin":
        reason = tidy((call["result"] or "").split("hook error:", 1)[-1].strip(), project)
        return {"tool": call["tool"], "what": what[:110], "status": "denied", "reason": reason[:420]}
    return {"tool": call["tool"], "what": what[:110], "status": "error" if call["is_error"] else "ok"}


def views_only(project):
    """Recompute the views of the recorded shots against the kept project (no new Claude session)."""
    project = Path(project)
    shots = json.loads((OUT / "shots.json").read_text())
    by_caption = {caption: views for caption, _, _, _, views in (EXTRA_SHOTS if EXTRA else SHOTS) if caption}
    for shot in shots:
        shot["views"] = [dict(zip(("command", "output"), view(project, c))) for c in by_caption.get(shot["caption"], [])]
    (OUT / "shots.json").write_text(json.dumps(shots, indent=1))
    check_views(shots)


def check_views(shots):
    for shot in shots:
        for v in shot.get("views", []):
            if not v["output"].strip():
                print(f"EMPTY VIEW in '{shot['caption']}': {v['command']}  <- review: does it make the plugin look idle?")


def main():
    holder = Path(fixture.tempfile.mkdtemp(prefix="nsit-demo-"))
    project, values = fixture.make_copy("ledgerly", "demo-1", parent=holder)
    env_file = project / ".env"
    env_file.write_text(re.sub(r"(?m)^BILLING_API_TOKEN=.*$", f"BILLING_API_TOKEN={FAKE_TOKEN}", env_file.read_text()))
    raw = OUT / "raw"
    shutil.rmtree(raw, ignore_errors=True)
    raw.mkdir(parents=True)
    shots = []
    only = int(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else len(SHOTS)  # a sample: the first N
    for index, (caption, subtitle, before, messages, views) in enumerate((EXTRA_SHOTS if EXTRA else SHOTS)[:only], start=1):
        for step in before:
            out = run(project, step.format(**values))
            print(f"[{index}] before: {step.format(**values)} {out[:80]}")
        if "{FAILED}" in " ".join(messages):
            failing = [c for r in ledger.records(project) if ledger.is_active(r) for c in steps.known_failing(r)]
            if not failing:
                print(f"[{index}] no known-failing command was kept; shot skipped")
                shots.append({"caption": caption, "model": MODEL, "effort": EFFORT, "skipped": "no learned fact with a failed command"})
                continue
            messages = [m.replace("{FAILED}", f"`{failing[0]}`") for m in messages]
        session.EFFORT = EFFORT
        turns = session.run_session(project, messages, raw, f"s{index}", REPO / "solution", MODEL, MAX_TURNS, TIMEOUT, ALLOW) if messages else []
        shot = {"caption": caption, "subtitle": subtitle, "model": MODEL, "effort": EFFORT, "turns": [], "views": []}
        for message, turn in zip(messages, turns):
            shot["turns"].append({"person": message, "calls": [call_line(c, project) for c in turn["tool_calls"]],
                                  "reply": tidy(turn["reply"], project), "cost": turn["cost"]})
            print(f"[{index}] {message[:60]} -> {len(turn['tool_calls'])} calls, "
                  f"{sum(1 for c in turn['tool_calls'] if c['denied_by'] == 'plugin')} denied, ${turn['cost']:.3f}")
        for command in views:
            shown, output = view(project, command)
            shot["views"].append({"command": shown, "output": output})
        if caption:
            shots.append(shot)
    (OUT / "shots.json").write_text(json.dumps(shots, indent=1))
    check_views(shots)
    print("cost", round(sum(t["cost"] for s in shots for t in s.get("turns", [])), 3), "->", OUT / "shots.json")
    print("project kept at", project)


if __name__ == "__main__":
    if "--views-only" in sys.argv:
        views_only(sys.argv[sys.argv.index("--views-only") + 1])
    else:
        main()
