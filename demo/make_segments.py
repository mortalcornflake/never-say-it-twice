"""Render the demo as one clip per screen and join them; the timing comes from demo/cues/shot-NN.json.
    python3 demo/make_segments.py <name> title beat:1 shot:1 beat:3 shot:3 [end]
Writes demo/out/<name>.mp4. Screens:
  title              drawn frame by frame (demo/title_card.py)
  end                the end card, a still for exactly END seconds
  beat:N             the shot's heading alone, a still for exactly the cue's `beat` seconds (font 50)
  shot:N             the build as a VHS clip (a shot with a person's message draws it boxed, the rest dimmed behind
                     it); if the build is shorter than the cue's `prompt` hold, its last frame held as a still for
                     the shortfall (the clip's real length is measured); then the cue states as stills: each
                     highlight from `start` (seconds from when the shot's screen appears) for `hold` seconds,
                     the plain screen between them; with no highlights, the plain screen for `hold_after_build`
Cue times are seconds of video, exact to a frame (40 ms): VHS's own clock drifts, so nothing timed is left to it.
Needs vhs and ffmpeg.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FPS = 25
lines = (HERE / "demo.tape").read_text().splitlines()
setup = lines[:next(i for i, l in enumerate(lines) if "show.py title" in l) - 1]
DEFAULTS = {"beat": 2.2, "highlights": [], "hold_after_build": 6.0}
END = 4.5  # seconds


def cues(n):
    path = HERE / "cues" / f"shot-{int(n):02d}.json"
    return {**DEFAULTS, **(json.loads(path.read_text()) if path.exists() else {})}


def vhs(body, output, font=25):
    head = [f"Set FontSize {font}" if l.startswith("Set FontSize") else
            f"Output {output.relative_to(HERE.parent)}" if l.startswith("Output ") else
            l.replace("__PATH__", os.environ["PATH"]) for l in setup]
    tape = output.with_suffix(".tape")
    tape.write_text("\n".join(head + body) + "\n")
    subprocess.run(["vhs", str(tape)], cwd=HERE.parent, check=True, capture_output=True)
    tape.unlink()


def still(png, seconds, output):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{seconds:.3f}", "-i", str(png),
                    "-vf", "scale=1920:1080,format=yuv420p", "-c:v", "libx264", "-r", str(FPS), str(output)], check=True)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True).stdout)


def render(i, screen):
    """[clips] for one screen."""
    kind, _, n = screen.partition(":")
    base = OUT / f"seg-{i:02d}"
    if kind == "title":  # the opening card, drawn frame by frame (demo/title_card.py): the name twice the hook's size
        sys.path.insert(0, str(HERE))
        from show import sessions_label
        subprocess.run([sys.executable, str(HERE / "title_card.py"), str(base.with_suffix(".mp4")),
                        f"real sessions: {sessions_label()}"], check=True)
        return [base.with_suffix(".mp4")]
    if kind == "end":
        png = base.with_name(base.name + "-end.png")
        vhs(["Hide", f'Type "clear; python3 demo/show.py end"', "Enter", "Wait+Screen /· · ·/", "Sleep 300ms", "Show",
             "Sleep 200ms", f"Screenshot {png.relative_to(HERE.parent)}"], base.with_name(base.name + "-x.mp4"))
        still(png, END, base.with_suffix(".mp4"))
        return [base.with_suffix(".mp4")]
    c = cues(n)
    if kind == "beat":
        png = base.with_name(base.name + "-beat.png")
        vhs(["Hide", f'Type "clear; python3 demo/show.py beat {n}"', "Enter", "Sleep 500ms", "Show", "Sleep 200ms",
             f"Screenshot {png.relative_to(HERE.parent)}"], base.with_name(base.name + "-x.mp4"), font=50)
        still(png, c["beat"], base.with_suffix(".mp4"))
        return [base.with_suffix(".mp4")]
    # shot: the build as a clip, then the stills of its states, timed in the file
    build = base.with_name(base.name + "-build.mp4")
    vhs(["Hide", f'Type "clear; python3 demo/show.py {n} --build-only"', "Enter", "Sleep 300ms", "Show",
         "Wait+Screen /· · ·/", "Sleep 80ms"], build)
    highlights = sorted(c["highlights"], key=lambda h: h["start"])
    shots = [f"Screenshot {(base.with_name(base.name + '-plain.png')).relative_to(HERE.parent)}"]
    for k, _ in enumerate(highlights):
        shots += ["Enter", "Sleep 400ms", f"Screenshot {(base.with_name(base.name + f'-h{k}.png')).relative_to(HERE.parent)}"]
    vhs(["Hide", f'Type "clear; python3 demo/show.py {n} --stills"', "Enter", "Sleep 300ms", "Show",
         "Wait+Screen /· · ·/", "Sleep 300ms"] + shots, base.with_name(base.name + "-x.mp4"))
    clips, t = [build], duration(build)  # t: seconds since the shot's screen appeared
    plain = base.with_name(base.name + "-plain.png")  # with a prompt, the prompt state (the build's last frame)
    if c.get("prompt") and c["prompt"]["hold"] > t:  # the prompt held for its reading time, the build counted in it
        out = base.with_name(base.name + "-prompt.mp4"); still(plain, c["prompt"]["hold"] - t, out); clips.append(out)
        t = c["prompt"]["hold"]
    if not highlights:
        out = base.with_name(base.name + "-hold.mp4"); still(plain, c["hold_after_build"], out); clips.append(out)
    for k, h in enumerate(highlights):
        begin = max(h["start"], t)
        if begin > t:
            out = base.with_name(base.name + f"-p{k}.mp4"); still(plain, begin - t, out); clips.append(out)
        out = base.with_name(base.name + f"-s{k}.mp4"); still(base.with_name(base.name + f"-h{k}.png"), h["hold"], out)
        clips.append(out)
        t = begin + h["hold"]
    return clips


def main():
    name, screens = sys.argv[1], sys.argv[2:]
    OUT.mkdir(exist_ok=True)
    warnings = OUT / "cue-warnings.txt"
    warnings.unlink(missing_ok=True)
    clips = [clip for i, screen in enumerate(screens) for clip in render(i, screen)]
    inputs = [a for p in clips for a in ("-i", str(p))]
    joined = "".join(f"[{i}:v]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", joined, "-map", "[v]", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), str(OUT / f"{name}.mp4")], check=True)
    for p in OUT.glob("seg-*"):
        p.unlink()
    print(f"{duration(OUT / (name + '.mp4')):.2f}")
    if warnings.exists():
        print("CUE WARNINGS:\n" + warnings.read_text())


if __name__ == "__main__":
    main()
