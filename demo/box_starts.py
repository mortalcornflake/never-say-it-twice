"""Measure a rendered cut against its narration table: every box's start, read from every frame of the video.
    python3 demo/box_starts.py <video.mp4> <narration table.json> <out.json>
Writes {"box id": seconds}, prints each box's difference from the plan, and counts frames showing a cursor block.
- A screen starts where the caption bar changes. The dark-captioned screens are the beat cards ("<n>.num"), then the
  cards after the cases (the summary "sum", the end card); the title card and the first beat card share one dark span, split at the last big change of the whole frame.
- A box starts at the first frame its yellow bar shows: a shot's first box at its screen's first bar frame, its other
  boxes at the screen's last bar changes (a build that prints a second boxed line adds a change in between).
"""
import json
import subprocess
import sys

FPS, W, H = 25, 64, 1080


def frames(video):
    """[(caption signature, bar blocks, whole-frame signature, cursor cells)] per frame."""
    def pipe(vf, size):
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(size)
            if len(b) < size:
                return
            yield b
    caps = pipe("crop=900:24:60:50,scale=90:4", 90 * 4 * 3)
    cols = pipe(f"crop={W}:{H}:40:0", W * H * 3)
    whole = pipe("scale=32:18", 32 * 18 * 3)
    for c, b, w in zip(caps, cols, whole):
        def px(x, y):
            o = (y * W + x) * 3
            return b[o], b[o + 1], b[o + 2]
        blocks = []
        for y in range(80, 1080, 2):
            r, g, bl = px(20, y)
            if r > 200 and g > 180 and bl < 170:  # the focus bar's yellow
                if blocks and y - blocks[-1][1] <= 6:
                    blocks[-1][1] = y
                else:
                    blocks.append([y, y])
        cursor = sum(1 for y in range(80, 1080, 4) for x in range(0, W, 4)
                     if (lambda p: p[0] > 230 and 200 < p[1] < 235 and 200 < p[2] < 235)(px(x, y)))
        yield c[:90], tuple(map(tuple, blocks)), w, cursor


def diff(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def main():
    video, table_path, out_path = sys.argv[1:4]
    plan = json.loads(open(table_path).read())["boxes"]
    fs = list(frames(video))
    cursor = [k for k, f in enumerate(fs) if f[3] > 6]
    cuts = [0] + [k for k in range(1, len(fs)) if diff(fs[k][0], fs[k - 1][0]) > 600] + [len(fs)]
    spans = list(zip(cuts, cuts[1:]))
    dark = lambda s: fs[s][0][0] < 100  # no caption bar: a title, beat or end card
    # the ids, in screen order: title, then per case its .num card and its shots' boxes, then the end card
    groups, nums, pending = [], [], False
    cards = [b["box"] for b in plan[1:] if "." not in b["box"]]  # the cards after the cases: "sum" (v8 on) and "end"
    for b in plan[1:]:
        if "." not in b["box"]:
            continue
        if b["box"].endswith(".num"):
            nums.append(b["box"])
            pending = True
            continue
        if pending or b["box"].endswith(".prompt") or not groups:
            groups.append([])
            pending = False
        groups[-1].append(b["box"])
    result = {plan[0]["box"]: 0.0}
    dark_spans = [s for s in spans if dark(s[0])]
    shot_spans = [s for s in spans if not dark(s[0])]
    first, *rest = dark_spans
    beats, tail = rest[:len(nums) - 1], rest[len(nums) - 1:]
    if len(tail) < len(cards):  # dark cards in a row (the summary, then the end card) share a span: split it at the
        s0, e0 = tail[-1]      # last big changes of the whole frame
        cuts_in = [k for k in range(s0 + 1, e0) if diff(fs[k][2], fs[k - 1][2]) > 2000][-(len(cards) - len(tail)):]
        tail = tail[:-1] + list(zip([s0] + cuts_in, cuts_in + [e0]))
    assert len(tail) == len(cards), (len(tail), cards)
    split = max(k for k in range(first[0] + 1, first[1]) if diff(fs[k][2], fs[k - 1][2]) > 2000)
    beat_starts = [split] + [s for s, _ in beats]
    assert len(beat_starts) == len(nums), (len(beat_starts), len(nums))
    for name, k in zip(nums, beat_starts):
        result[name] = round(k / FPS, 2)
    assert len(shot_spans) == len(groups), (len(shot_spans), len(groups))
    for (s, e), names in zip(shot_spans, groups):
        events, prev = [], ()
        for k in range(s, e):
            if fs[k][1] and fs[k][1] != prev:
                events.append(k)
            prev = fs[k][1]
        picks = [events[0]] + (events[len(events) - (len(names) - 1):] if len(names) > 1 else [])
        for name, k in zip(names, picks):
            result[name] = round(k / FPS, 2)
    for name, (s, _) in zip(cards, tail):
        result[name] = round(s / FPS, 2)
    ordered = {b["box"]: result[b["box"]] for b in plan}
    json.dump(ordered, open(out_path, "w"), indent=1)
    worst = 0.0
    for b in plan:
        d = ordered[b["box"]] - b["starts"]
        worst = max(worst, abs(d))
        print(f"{b['box']:15} plan {b['starts']:7.2f}  rendered {ordered[b['box']]:7.2f}  {d:+.2f}")
    print(f"frames {len(fs)}, cursor frames {len(cursor)}, largest difference {worst:.2f} s")


if __name__ == "__main__":
    main()
