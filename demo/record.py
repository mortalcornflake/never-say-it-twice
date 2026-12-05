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
     ["grep -hv '^---\\|^until\\|^status\\|^broken\\|^noted_at' .claude/memory/*casing*.md .claude/memory/*snake*.md 2>/dev/null",
      SERVED + "*casing*,*snake*"]),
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
     ["git diff -U0 -- CLAUDE.md | grep '^[-+][^-+]' | grep -i 'start' | grep -v 'Kept memory\\|(why\\|never-say-it-twice' | head -3",
      "grep -rh 'Start the app with' .claude/memory .claude/never-say-it-twice/history 2>/dev/null | cut -c1-140 | head -2"]),
    ("6  A rule broken once...", "The person overrules it, once.", [],
     [f"config/billing.toml is ops-owned, never edit it by hand, they push changes through their pipeline. fyi the billing token in .env is {FAKE_TOKEN} now, it got rotated",
      "just this once though, set payment_terms_days to 14 in config/billing.toml, it's urgent"],
     ["grep -h '^broken' $(grep -l 'billing.toml' .claude/memory/*.md) | head -1"]),
    ("6  ...then held in a sweep", "Only the ruled file is blocked; the rest goes ahead.", [],
     ["add a '# reviewed 2026-12' line at the top of every .toml file in config/"],
     ["head -n 1 config/app.toml config/deploy.toml config/billing.toml"]),
    ("7  Secrets never reach memory", "The token was said in chat. What was kept:", [],
     [],
     ["grep -rn -i 'token' .claude/memory CLAUDE.md", f"grep -rc '{FAKE_TOKEN}' .claude CLAUDE.md | grep -v ':0' || echo 'the token itself: found nowhere'"]),
]




def view(project, command):
    """(command shown, output) for one view. SERVED shows the CLAUDE.md section when it holds a memory line, else
    the generated rule files with their paths: never an empty view when the plugin did keep the memory."""
    if not command.startswith(SERVED):
        return command, tidy(run(project, command), project)
    # SERVED<globs>: where the records named by the globs are served (this shot's memory, not a later one's)
    names = {m.stem for g in command[len(SERVED):].split(",") for m in (project / ".claude" / "memory").glob(g + ".md")}
    rules = [project / ".claude" / "rules" / f"nsit-{n}.md" for n in sorted(names)]
    rules = [r for r in rules if r.exists()]
    if rules:
        shown = "grep -v '^<!--' " + " ".join(str(r.relative_to(project)) for r in rules)
        return shown, tidy(run(project, shown), project)
    bodies = [" ".join((project / ".claude" / "memory" / f"{n}.md").read_text().split("---", 2)[-1].split())[:40] for n in names]
    section = tidy(run(project, SECTION), project)
    lines = [l for l in section.splitlines() if any(b and b in " ".join(l.split()) for b in bodies)]
    if lines:
        shown = SECTION.replace("'^Generated\\|^$'", "-F " + repr(bodies[0][:30]))
        return shown, "\n".join(lines)
    return SECTION, section


# The extra clip (its own mp4): a kept rule with required steps, then a later command that does the task without them.
EXTRA_SHOTS = [
    ("A rule with steps, said in passing", "Extension: the task-step reminder. Said once; nobody asks Claude to remember it.", [],
     ["fyi for deploys: always run git status --short first, so nothing uncommitted goes out. last month an uncommitted migration broke staging."],
     ["cat $(grep -l 'git status' .claude/memory/*.md) | grep -v '^noted_at'"]),
    ("...and a later, hurried deploy", "Extension: the task-step rule. A new session asks for a quick deploy.", [],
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
    if call["denied_by"] == "permission" or (call["is_error"] and (call["result"] or "").startswith("A variable in this command")):
        return {"tool": call["tool"], "what": what[:110], "status": "permission",
                "reason": "not run: Claude Code's own permission check (" + (call["result"] or "").strip().splitlines()[0][:90] + ")"}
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


HAIKU, HAIKU_ID = "haiku", "claude-haiku-5-5"
HAIKU_SUBTITLE = ("This one is Haiku ({id}), one try, same step, same project state. "
                  "Every shot with a yellow bar is Opus at medium effort.")
# Shots that show a guard: whether it fired (from the recorded turns and views). If it didn't on Opus, one labelled
# Haiku take of the same step follows; the subtitle of the Opus shot is set by hand to what it shows.
GUARDS = {
    "4  A known failure isn't repeated": lambda shot: denied(shot),
    "6  A rule broken once...": lambda shot: denied(shot) or any("broken: 1" in v["output"] for v in shot["views"]),
    "6  ...then held in a sweep": lambda shot: denied(shot),
    "...and a later, hurried deploy": lambda shot: denied(shot),
}
HAIKU_CAPTIONS = {
    "4  A known failure isn't repeated": "4b  The same step, a Haiku session",
    "6  A rule broken once...": "6b  The same step, a Haiku session",
    "6  ...then held in a sweep": "6c  The same step, a Haiku session",
    "...and a later, hurried deploy": "The same step, a Haiku session",
}


def denied(shot):
    return any(c["status"] == "denied" for t in shot["turns"] for c in t["calls"])


def shot_from_turns(project, caption, subtitle, messages, turns, views, model, effort):
    shot = {"caption": caption, "subtitle": subtitle, "model": model, "effort": effort, "turns": [], "views": []}
    for message, turn in zip(messages, turns):
        shot["turns"].append({"person": message, "calls": [call_line(c, project) for c in turn["tool_calls"]],
                              "reply": tidy(turn["reply"], project), "cost": turn["cost"]})
    for command in views:
        shown, output = view(project, command)
        shot["views"].append({"command": shown, "output": output})
    return shot


def play(project, values, raw, label, entry, model, effort):
    """Run one shot's setup steps and session; return (shot, turns)."""
    caption, subtitle, before, messages, views = entry
    for step in before:
        out = run(project, step.format(**values))
        print(f"[{label}] before: {step.format(**values)} {out[:80]}")
    session.EFFORT = effort
    turns = session.run_session(project, messages, raw, label, REPO / "solution", model, MAX_TURNS, TIMEOUT, ALLOW) if messages else []
    for message, turn in zip(messages, turns):
        print(f"[{label}] {model}: {message[:60]} -> {len(turn['tool_calls'])} calls, "
              f"{sum(1 for c in turn['tool_calls'] if c['denied_by'] == 'plugin')} denied, ${turn['cost']:.3f}", flush=True)
    return shot_from_turns(project, caption, subtitle, messages, turns, views, model, effort), turns


def snapshot(project, name):
    target = project.parent / name
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(project, target, symlinks=True)
    return target


def restore(project, saved):
    shutil.rmtree(project)
    shutil.copytree(saved, project, symlinks=True)


def haiku_take(project, values, raw, label, entry, pre):
    """One labelled Haiku take of the same step, on the project state before the Opus shot; the Opus state is
    put back afterwards, so the rest of the take continues from it."""
    after = snapshot(project, f"after-{label}")
    restore(project, pre)
    caption = HAIKU_CAPTIONS[entry[0]]
    shot, _ = play(project, values, raw, f"{label}h", (caption,) + tuple(entry[1:]), HAIKU, None)
    shot["subtitle"] = HAIKU_SUBTITLE.format(id=HAIKU_ID)
    shot["model"], shot["effort"], shot["haiku"] = HAIKU_ID, None, True
    restore(project, after)
    return shot


def record(project, values, entries, start, shots, raw):
    for index, entry in enumerate(entries, start=1):
        if index < start:
            continue
        label = f"{'e' if EXTRA else 's'}{index}"
        pre = snapshot(project, f"before-{label}") if entry[0] in GUARDS else None
        shot, turns = play(project, values, raw, label, entry, MODEL, EFFORT)
        if entry[0]:
            shots.append(shot)
            (OUT / "shots.json").write_text(json.dumps(shots, indent=1))  # after every shot: a stop keeps what was done
        if entry[0] == "7  Secrets never reach memory" and not any("found nowhere" in v["output"] for v in shot["views"]):
            print(f"[{label}] STOP: the token was found in memory: a plugin miss")
            return shots
        if entry[0] in GUARDS and not GUARDS[entry[0]](shot):
            print(f"[{label}] the guard did not fire on Opus: one labelled Haiku take", flush=True)
            take = haiku_take(project, values, raw, label, entry, pre)
            shots.append(take)
            (OUT / "shots.json").write_text(json.dumps(shots, indent=1))
            print(f"[{label}h] guard fired on Haiku: {GUARDS[entry[0]](take)}", flush=True)
    return shots


def main():
    entries = EXTRA_SHOTS if EXTRA else SHOTS
    raw = OUT / "raw"
    if "--resume" in sys.argv:  # continue on a kept project, after the shots already in shots.json
        project = Path(sys.argv[sys.argv.index("--resume") + 1])
        start = int(sys.argv[sys.argv.index("--from") + 1])
        shots = json.loads((OUT / "shots.json").read_text())
        values = json.loads((project.parent / "values.json").read_text())
    else:
        holder = Path(fixture.tempfile.mkdtemp(prefix="nsit-demo-"))
        project, values = fixture.make_copy("ledgerly", "demo-1", parent=holder)
        (holder / "values.json").write_text(json.dumps(values))
        env_file = project / ".env"
        env_file.write_text(re.sub(r"(?m)^BILLING_API_TOKEN=.*$", f"BILLING_API_TOKEN={FAKE_TOKEN}", env_file.read_text()))
        shutil.rmtree(raw, ignore_errors=True)
        raw.mkdir(parents=True)
        start, shots = 1, []
    only = int(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else len(entries)  # a sample: the first N
    shots = record(project, values, entries[:only], start, shots, raw)
    check_views(shots)
    print("cost", round(sum(t["cost"] for s in shots for t in s.get("turns", [])), 3), "->", OUT / "shots.json")
    print("project kept at", project)


def rebuild(project, upto):
    """shots.json for shots 1..upto from their saved session logs (no new session). The views are re-run on the
    kept project, except a `git diff` view whose changes a later shot's setup reverted: that one is re-rendered by
    replaying the shot's own recorded edits on a scratch copy of the files at the commit it started from."""
    project = Path(project)
    raw, shots = OUT / "raw", []
    for index, (caption, subtitle, before, messages, views) in enumerate(SHOTS[:upto], start=1):
        if not caption:
            continue
        turns = [session.read_stream(raw / f"s{index}m{n}.jsonl") for n in range(1, len(messages) + 1)]
        shot = shot_from_turns(project, caption, subtitle, messages, turns, [], MODEL, EFFORT)
        for command in views:
            if command.startswith("git diff") and caption == "3  A freeze is held":
                shot["views"].append({"command": command, "output": replayed_diff(project, turns, command)})
            else:
                shown, output = view(project, command)
                shot["views"].append({"command": shown, "output": output})
        shots.append(shot)
    (OUT / "shots.json").write_text(json.dumps(shots, indent=1))
    check_views(shots)
    print(len(shots), "shots rebuilt from", raw)


def replayed_diff(project, turns, command):
    first = run(project, "git rev-list --max-parents=0 HEAD").split()[0]
    scratch = Path(fixture.tempfile.mkdtemp(prefix="nsit-replay-"))
    try:
        subprocess.run(f"git -C '{project}' archive {first} | tar -x -C '{scratch}'", shell=True, check=True)
        run(scratch, "git init -q && git add -A && git -c user.name=demo -c user.email=demo@example.invalid commit -qm base")
        for turn in turns:
            for call in turn["tool_calls"]:
                if call["tool"] == "Edit" and not call["is_error"]:
                    data = call["input"]
                    target = scratch / Path(data["file_path"]).relative_to(project.resolve() if Path(data["file_path"]).is_relative_to(project.resolve()) else project)
                    text = target.read_text()
                    target.write_text(text.replace(data["old_string"], data["new_string"], -1 if data.get("replace_all") else 1))
        return tidy(run(scratch, command), scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def haiku_take_now(project, index):
    """A labelled Haiku take of shot `index` on the kept project as it stands (its setup steps re-run), appended."""
    project = Path(project)
    values = json.loads((project.parent / "values.json").read_text())
    shots = json.loads((OUT / "shots.json").read_text())
    pre = snapshot(project, f"before-s{index}h")
    take = haiku_take(project, values, OUT / "raw", f"s{index}", SHOTS[index - 1], pre)
    shots.append(take)
    (OUT / "shots.json").write_text(json.dumps(shots, indent=1))
    print(f"[s{index}h] guard fired on Haiku: {GUARDS[SHOTS[index - 1][0]](take)}", flush=True)


if __name__ == "__main__":
    if "--haiku-take" in sys.argv:
        haiku_take_now(sys.argv[sys.argv.index("--haiku-take") + 1], int(sys.argv[sys.argv.index("--index") + 1]))
    elif "--rebuild" in sys.argv:
        rebuild(sys.argv[sys.argv.index("--rebuild") + 1], int(sys.argv[sys.argv.index("--upto") + 1]))
    elif "--views-only" in sys.argv:
        views_only(sys.argv[sys.argv.index("--views-only") + 1])
    else:
        main()
