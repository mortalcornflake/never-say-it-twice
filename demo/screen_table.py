"""The cut's box table before a full render: every box's start and hold as the renderer will place them, from the same
numbers it uses (the title, beats and end from demo/cues/title.json and the cues; each box's hold from its cue) and each
shot's build measured from a build-only VHS clip (VHS's clock drifts, so builds are measured, never computed), in
whole frames counted from the start of the cut, as make_segments.py cuts them. Compared with the narration's plan
(the table named in demo/cues/title.json) where a box has an id there.
    python3 demo/screen_table.py title beat:1 shot:1 ... end     (the same screen list as make.sh --screens)
Prints a markdown table and the checks: every first state's build inside its hold (with 1.0 s to spare, the plan's
rule), and every box within 0.3 s of the plan. About 5 s of VHS per shot.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_segments as ms  # noqa: E402

FPS = ms.FPS


def build_seconds(n):
    clip = ms.OUT / f"table-build-{n}.mp4"
    ms.vhs(["Hide", f'Type "clear; python3 demo/show.py {n} --build-only"', "Enter", "Sleep 300ms", "Show",
            "Wait+Screen /· · ·/", "Sleep 80ms"], clip)
    seconds = ms.duration(clip)
    clip.unlink()
    return seconds


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main():
    ms.OUT.mkdir(exist_ok=True)
    table = json.loads((HERE.parent / ms.title_seconds().get("table", "demo/cues/narration_timing.json")).read_text())
    plan = {b["box"]: b for b in table["boxes"]}
    planned, frames = 0.0, 0
    rows, problems = [], []

    def advance(seconds):  # a still, as ms.still cuts it: returns its start (s, on the frame grid)
        nonlocal planned, frames
        start = frames / FPS
        planned += seconds
        frames = round(planned * FPS)
        return start

    titles = ms.title_seconds()
    for screen in sys.argv[1:]:
        kind, _, n = screen.partition(":")
        if kind == "title":
            planned += titles["length"]
            frames = round(titles["length"] * FPS)
            rows.append(("title", "Title card", 0.0, titles["length"], ""))
        elif kind == "sum":
            rows.append(("sum", "Summary card", advance(titles["sum"]), titles["sum"], ""))
        elif kind == "end":
            rows.append(("end", "End card", advance(titles["end"]), titles["end"], ""))
        elif kind == "beat":
            c = ms.cues(n)
            rows.append((c.get("beat_id", ""), f"Beat {n}", advance(c["beat"]), c["beat"], ""))
        else:
            c = ms.cues(n)
            build = build_seconds(n)
            screen_start = frames / FPS
            frames += round(build * FPS)
            highlights = sorted(c["highlights"], key=lambda h: h["start"])
            boxes = ([(c["prompt"].get("id", "prompt"), c["prompt"]["hold"])] if c.get("prompt") else []) + \
                [(h.get("id", f"h{k}"), h["hold"]) for k, h in enumerate(highlights)]
            for k, (box, hold) in enumerate(boxes):
                if k == 0:  # the build runs inside the first state
                    advance(hold)
                    start = screen_start
                    spare = hold - build
                    note = f"build {build:.2f} s inside, {spare:.2f} s to spare"
                    if spare < 1.0:
                        problems.append(f"{box}: build {build:.2f} s leaves {spare:.2f} s of its {hold} s hold (< 1.0 s)")
                else:
                    start, note = advance(hold), ""
                rows.append((box, c["caption"] if k == 0 else "", start, hold, note))
    print("| Box | Screen | Starts (as cut) | Plan | Diff | Hold | Note |\n|---|---|---|---|---|---|---|")
    for box, name, start, hold, note in rows:
        p = plan.get(box)
        diff = start - p["starts"] if p else None
        if p and abs(diff) > 0.3:
            problems.append(f"{box}: starts {start:.2f} s, plan {p['starts']:.2f} s ({diff:+.2f} s)")
        print(f"| {box} | {name} | {fmt(start)} | {fmt(p['starts']) if p else ''} | {'' if diff is None else f'{diff:+.2f}'} "
              f"| {hold} | {note} |")
    print(f"\nTotal: {fmt(frames / FPS)} ({frames / FPS:.2f} s); plan "
          f"{table['total_planned_s']} s")
    print("Problems:" if problems else "Every first state holds its build with 1.0 s to spare; every box within 0.3 s.")
    for line in problems:
        print("  " + line)


if __name__ == "__main__":
    main()
