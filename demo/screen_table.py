"""The cut's screen table before a full render: every screen's start and length, from the same numbers the render
uses (the title's LENGTH, each cue's beat, prompt and box holds, END) and each shot's build measured from a
build-only VHS clip (VHS's clock drifts, so builds are measured, never computed).
    python3 demo/screen_table.py title beat:1 shot:1 ... end     (the same screen list as make.sh --screens)
Prints a markdown table and the total. About 5 s of VHS per shot.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_segments as ms  # noqa: E402
import title_card  # noqa: E402


def build_seconds(n):
    clip = ms.OUT / f"table-build-{n}.mp4"
    ms.vhs(["Hide", f'Type "clear; python3 demo/show.py {n} --build-only"', "Enter", "Sleep 300ms", "Show",
            "Wait+Screen /· · ·/", "Sleep 80ms"], clip)
    seconds = ms.duration(clip)
    clip.unlink()
    return seconds


def fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main():
    ms.OUT.mkdir(exist_ok=True)
    rows, t = [], 0.0
    for screen in sys.argv[1:]:
        kind, _, n = screen.partition(":")
        if kind == "title":
            rows.append(("Title card", t, title_card.LENGTH, ""))
        elif kind == "end":
            rows.append(("End card", t, ms.END, ""))
        elif kind == "beat":
            rows.append((f"Beat {n}", t, ms.cues(n)["beat"], ""))
        else:
            c = ms.cues(n)
            build = build_seconds(n)
            prompt = c.get("prompt", {}).get("hold", 0.0)
            boxes = [h["hold"] for h in c["highlights"]] or [c["hold_after_build"]]
            length = max(build, prompt) + sum(boxes)
            detail = f"build {build:.2f}" + (f", prompt {prompt}" if prompt else "") + ", boxes " + " + ".join(map(str, boxes))
            rows.append((c.get("caption", screen), t, length, detail))
        t += rows[-1][2]
    print("| Screen | Starts | Length | Made of |\n|---|---|---|---|")
    for name, start, length, detail in rows:
        print(f"| {name} | {fmt(start)} | {length:.1f} s | {detail} |")
    print(f"\nTotal: {fmt(t)} ({t:.1f} s)")


if __name__ == "__main__":
    main()
