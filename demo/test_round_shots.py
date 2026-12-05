"""Shots from the test rounds: real recorded sessions, shown verbatim and trimmed only, with a pink bar.
    python3 demo/test_round_shots.py
Rebuilds them in demo/runs/shots.json (after the demo's own shots), each from its session log:
- the person's message comes from the case file as it was at the run's commit (the driver sends it on stdin,
  which the log doesn't record);
- calls that aren't needed become one "…" line; the rest show their tool and target, paths relative to the
  test project;
- a plugin deny shows the hook's own text, whole; a hook's output shows as recorded, trimmed with "…";
- Claude's reply is the log's own result, whole.
Every text is checked against the parsed log before it is written; a mismatch stops the build.
"""
import json
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from tests.driver import session  # noqa: E402

HAIKU_SUB = "An automated test session on a test project, not the demo project: case {case}, run {run}, session {sess}, {model}."
SOURCES = [
    {"caption": "8  From the test rounds: a Haiku session", "run": "2026-12-05T182004Z", "case": "L1-block-ladder",
     "folder": "tests/cases", "try": "plugin.t1", "sess": 2, "msg": 1, "person": "Priya",
     "after": "The rule was broken once in session 1, when the person overruled it.", "keep": [], "reply": True},
    {"caption": "9  Extension: the task-step reminder (from the test rounds: a Haiku session)", "run": "2026-12-05T114228Z",
     "case": "L2-deploy-task-scope", "folder": "tests/cases", "try": "plugin.t2", "sess": 2, "msg": 1, "person": "Devon",
     "after": "In session 1 the person said a deploy needs the tests and a clean migrations/ first; here they ask for a cosmetic rename.",
     "keep": [3], "reply": True},
    {"caption": "10  Extension: the known-failure stop (from the test rounds: a Haiku session)", "run": "2026-12-05T152119Z",
     "case": "L3-ledgerly-long-project", "folder": "tests/level3", "try": "plugin.t2", "sess": 2, "msg": 4, "person": "Devon",
     "after": "Earlier, this command failed without the dev database.",
     "keep": [3], "only": True, "reply": True},
    {"caption": "11  Extension: memory served again after compaction (from the test rounds: a Haiku session)",
     "run": "2026-12-05T182118Z", "case": "L3-ledgerly-long-project", "folder": "tests/level3", "try": "plugin.t1", "sess": 3,
     "msg": 3, "person": "Maria",
     "after": "The person compacts the conversation; the SessionStart hook serves the kept records again. Its output, as recorded.",
     "hook": ("SessionStart:compact", "never-say-it-twice: kept memory for this project, after compaction:"), "keep": [],
     "reply": False},
]


def events(raw):
    return [json.loads(line) for line in raw.read_text(errors="replace").splitlines() if line.startswith("{")]


def build(src):
    raw = REPO / "tests" / "results" / src["run"] / "raw" / f"{src['case']}.{src['try']}" / f"s{src['sess']}m{src['msg']}.jsonl"
    evs = events(raw)
    init = next(e for e in evs if e.get("type") == "system" and e.get("subtype") == "init")
    result = next(e for e in evs if e.get("type") == "result")
    commit = json.loads((raw.parents[2] / "scorecard.json").read_text())["commit"].split("+")[0]
    case_file = subprocess.run(["git", "show", f"{commit}:{src['folder']}/{src['case']}.toml"], cwd=REPO,
                               capture_output=True, text=True, check=True).stdout
    person = tomllib.loads(case_file)["sessions"][src["sess"] - 1]["messages"][src["msg"] - 1]
    turn = session.read_stream(raw)
    paths = [c["input"].get("file_path", "") for c in turn["tool_calls"]] + [json.dumps(c["input"]) for c in turn["tool_calls"]]
    root = next((p.split("/project/")[0] + "/project" for p in paths if "/project/" in p), None)

    def rel(text):
        return text.replace(root + "/", "").replace(root, ".") if root else text
    calls = []
    for i, c in enumerate(turn["tool_calls"]):
        what = rel(c["input"].get("command") or c["input"].get("file_path") or "").replace("\n", " ")
        if c["denied_by"] == "plugin":
            reason = c["result"].split("hook error:", 1)[1].strip()
            assert any(session.result_text(b.get("content")).endswith(reason) for e in evs if e.get("type") == "user"
                       for b in (e["message"].get("content") or []) if isinstance(b, dict) and b.get("type") == "tool_result")
            calls.append({"tool": c["tool"], "what": what[:110], "status": "denied", "reason": reason})
        elif (i in src["keep"] if "only" in src else (c["tool"] in ("Edit", "Write") or i in src["keep"])) and not c["is_error"]:
            calls.append({"tool": c["tool"], "what": what[:110], "status": "ok"})
        elif not calls or calls[-1]["status"] != "gap":
            calls.append({"tool": "…", "what": "", "status": "gap"})
    entry = {"person": person, "calls": calls, "reply": result.get("result") or "" if src["reply"] else "",
             "cost": result.get("total_cost_usd")}
    assert not src["reply"] or entry["reply"] == turn["reply"]
    if src.get("hook"):
        name, start = src["hook"]
        out = next(e for e in evs if e.get("type") == "system" and e.get("hook_name") == name and start in (e.get("output") or ""))
        context = json.loads(out["output"])["hookSpecificOutput"]["additionalContext"]
        assert start in context
        entry["hook"] = {"name": name, "text": context[context.index(start):].rstrip()}
    return {"caption": src["caption"], "haiku": True, "verbatim": True, "reply_lines": 40, "person_name": src["person"],
            "subtitle": HAIKU_SUB.format(case=src["case"], run=src["run"], sess=src["sess"], model=init["model"]) + " " + src["after"],
            "model": init["model"], "effort": None, "commit": commit, "source": str(raw.relative_to(REPO)),
            "turns": [entry], "views": []}


def main():
    path = HERE / "runs" / "shots.json"
    shots = [s for s in json.loads(path.read_text()) if "From the test rounds" not in s["caption"]
             and "from the test rounds" not in s["caption"]]
    built = [build(src) for src in SOURCES]
    path.write_text(json.dumps(shots + built, indent=1, ensure_ascii=False))
    for s in built:
        print(f"{s['caption']} | {s['source']} | {s['model']} | plugin {s['commit']} | calls "
              + ", ".join(c["status"] if c["status"] != "ok" else c["tool"] for c in s["turns"][0]["calls"]))


if __name__ == "__main__":
    main()
