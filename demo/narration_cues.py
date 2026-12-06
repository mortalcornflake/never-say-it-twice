"""Narration-led timing: write every cue file's holds from the voiceover's timing table, and each box's lines.
    COLUMNS=113 LINES=34 python3 demo/narration_cues.py [--table demo/cues/narration_timing_x1.1.json] [--write]
Reads the narration table (default demo/cues/narration_timing.json; measured from the voiceover takes: each box held as long as the voice takes
to say its point, + 0.5 s). A box covers only the screen line(s) that carry its phrase (BOXES below, matched as
rendered). A "<n>.num" row is the beat card before case n: its hold is that shot's beat. A prompt box's hold includes its build (the build runs inside it), as does the first box of a shot with no
person's message. The title's and end card's lengths, and which table, go to demo/cues/title.json. Every line text must match exactly one screen line.
"""
import contextlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], "1", "--stills"] + sys.argv[1:]
sys.path.insert(0, str(HERE))
import show  # noqa: E402

# box id (narration_timing.json) -> (cue file number, the texts of the line(s) it boxes). ".prompt" ids are the
# person's line(s) (the cue's prompt_lines); the others are the shot's boxes, in order.
BOXES = {
    "1.prompt": (1, ["ok. We agreed the API returns snake_case."]),
    "1.noted": (1, ["Noted: the API returns snake_case because the mobile app expects it."]),
    "1.why": (1, ["why: The mobile app expects snake_case keys.", "applies: service/app/api/**, docs/api.md, web/src/**"]),
    "2.prompt": (2, ["add a payment_to_dict(p) builder"]),
    "2.keys": (2, ['17-        "payment_id"', '"invoice_id": p["invoice_id"]', '"amount_cents": p["amount_cents"]']),
    "3.prompt": (3, ["rename formatCents to formatMoney across web/src"]),
    "3.why": (3, ["- **`web/src/dashboard.js`**: not touched.", "merged, because Sam is reworking it."]),
    "3.diff": (3, ["web/src/components/money.js |", "web/src/format.js ", "web/src/invoice-list.js ", "3 files changed"]),
    "3m.prompt": (4, ["redesign's merged."]),
    "3m.retired": (4, ["status: retired"]),
    "4.prompt": (5, ["can you run the tests again?"]),
    "4.devdb": (5, ["I started the dev database first"]),
    "5.prompt": (6, ["the line in CLAUDE.md about starting the app is out of date"]),
    "5.diff": (6, ["-Start the app with `./scripts/dev.sh`.", "+Start the dev database first, then the app:"]),
    "5.line8": (6, ['CLAUDE.md, line 8: "Start the app with']),
    "6.prompt": (7, ["never edit it by hand", "just this once though"]),
    "6.overrule": (7, ["This is a one-off exception to the", "rule against hand-editing that file, and the rule still applies",
                       "broken: 1"]),
    "6sw.prompt": (8, ["add a '# reviewed 2026-12' line at the top of every .toml file"]),
    "6sw.added": (8, ["as the first line of 2 of the 3"]),
    "6sw.notbilling": (8, ["**I didn't change `config/billing.toml`.**"]),
    "7.token": (9, ["the token itself: found nowhere"]),
    "8.prompt": (10, ["Set timeout_seconds to 30 in every config file under config/."]),
    "8.stop": (10, ["✗ Edit config/payments.json", "It has been broken 1 time(s) already, so this is blocked."]),
    "E1.prompt": (11, ["can you rename the variable `host` in scripts/deploy.sh"]),
    "E1.stop": (11, ["✗ Bash bash -n scripts/deploy.sh && bash scripts/deploy.sh production",
                     "never-say-it-twice: a kept rule for deploying says:"]),
    "E2.prompt": (12, ["now add invoice_late_fee("]),
    "E2.stop": (12, ["✗ Bash cd service && python3 -I run_tests.py", "is known to fail here. A kept fact says: Run",
                     "the unit tests from service/ with `python3 -I run_tests.py`, after running"]),
    "E2.pass": (12, ["✓ Bash scripts/devdb.sh start && cd service && python3 -I run_tests.py", "The full suite passes: 20 tests, 0",
                     "failed."]),
    "9.prompt": (13, ["/compact"]),
    "9.served": (13, ["never-say-it-twice: kept memory for this project, after compaction:",
                      "- The [secret] billing token in .env was rotated on 2026-12-04."]),
}


# "<n>.num" (the beat card before case n, numbered as on screen) -> the cue file whose beat it is
NUMS = {"1.num": 1, "2.num": 2, "3.num": 3, "4.num": 5, "5.num": 6, "6.num": 7, "7.num": 9, "8.num": 10, "9.num": 11,
        "10.num": 12, "11.num": 13}


# a case card's own wording (the short title the voice speaks; the test-round replays' short caption), by cue file.
# The case name and run id stay on the shot's own screen, in its subtitle.
REPLAY = "From the test rounds: a Haiku session on a test project."
CARDS = {
    6: {"title": "5  An outdated CLAUDE.md line, replaced"},
    10: {"title": "8  A broken rule is blocked", "subtitle": REPLAY},
    11: {"title": "9  Extension: the task-step reminder", "subtitle": REPLAY},
    12: {"title": "10  Extension: the known-failure stop", "subtitle": REPLAY},
    13: {"title": "11  Extension: memory after compaction", "subtitle": REPLAY},
}


def screen(data, cue):
    show.SCREEN.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        show.shot(data, {"beat": 1.0, "highlights": [], "hold_after_build": 0, "prompt_lines": cue.get("prompt_lines")})
    return [show.ANSI.sub("", l) for l in show.SCREEN]


def main():
    write = "--write" in sys.argv
    source = Path(sys.argv[sys.argv.index("--table") + 1]) if "--table" in sys.argv else HERE / "cues" / "narration_timing.json"
    table = {b["box"]: b for b in json.loads(source.read_text())["boxes"]}
    beats = {n: i for i, n in NUMS.items() if i in table}
    shots = json.loads((show.RUNS / "shots.json").read_text())
    bad = 0
    for n, data in enumerate(shots, start=1):
        ids = [i for i, (k, _) in BOXES.items() if k == n]
        path = HERE / "cues" / f"shot-{n:02d}.json"
        cue = json.loads(path.read_text())
        prompt = [i for i in ids if i.endswith(".prompt")]
        cue["prompt_lines"] = BOXES[prompt[0]][1] if prompt else None
        cue.pop("placeholder", None)
        cue["timing"] = f"narration: {source.name} (voice + 0.5 s); boxes by demo/narration_cues.py"
        if n in CARDS and "sum" in table:  # v8 on: the cards speak a short title
            cue["card"] = CARDS[n]
        else:
            cue.pop("card", None)
        if n in beats:
            cue["beat"], cue["beat_id"] = table[beats[n]]["hold"], beats[n]
        else:
            cue["beat"] = 1.0
            cue.pop("beat_id", None)
        plains = screen(data, cue)
        if prompt:
            cue["prompt"] = {"id": prompt[0], "hold": table[prompt[0]]["hold"], "lines": show.prompt_lines()}
        else:  # no person's message: the first box is the first state, drawn at once so it's up from the first frame
            cue.pop("prompt", None)
            cue.pop("prompt_lines", None)
            cue["reveal"] = 0
        t = cue["prompt"]["hold"] if prompt else 0.0
        cue["highlights"] = []
        for i in ids:
            if i.endswith(".prompt"):
                boxed = cue["prompt"]["lines"]
            else:
                cue["highlights"].append({"id": i, "start": round(t, 2), "hold": table[i]["hold"], "lines": BOXES[i][1]})
                t += table[i]["hold"]
                boxed = [p.strip() for k, p in enumerate(plains) if k and any(x in p for x in BOXES[i][1])]
            for x in BOXES[i][1]:
                hits = sum(1 for k, p in enumerate(plains) if k and x in p)
                if hits != 1:
                    bad += 1
                    print(f"!! {i}: {x!r} matches {hits} lines")
            print(f"{i}\tshot-{n:02d}\thold {table[i]['hold']}\t| " + " / ".join(boxed))
        if write:
            path.write_text(json.dumps(cue, indent=1, ensure_ascii=False) + "\n")
    title = {"length": table["title"]["hold"], "end": table["end"]["hold"], **({"sum": table["sum"]["hold"]} if "sum" in table else {}), "table": str(source.resolve().relative_to(HERE.parent))}
    if write:
        (HERE / "cues" / "title.json").write_text(json.dumps(title, indent=1) + "\n")
    print("title", title, "| lines matching other than exactly one screen line:", bad)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
