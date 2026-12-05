"""Render the demo as one clip per screen and join them: title beats at a larger font, then the shots.
    python3 demo/make_segments.py <name> title beat:1 shot:1 beat:3 shot:3 [end]
Writes demo/out/<name>.mp4. Screens: title | end | beat:N (the shot's heading alone, ~2 s, font 50) |
shot:N (the shot with its focus steps, then a 3 s hold, font 25). Needs vhs and ffmpeg.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
lines = (HERE / "demo.tape").read_text().splitlines()
setup = lines[:next(i for i, l in enumerate(lines) if "show.py title" in l) - 1]


def tape(screen, output):
    kind, _, n = screen.partition(":")
    font = 50 if kind == "beat" else 25
    head = [f"Set FontSize {font}" if l.startswith("Set FontSize") else
            f"Output {output}" if l.startswith("Output ") else l.replace("__PATH__", os.environ["PATH"]) for l in setup]
    if kind == "beat":
        body = ["Hide", f'Type "clear; python3 demo/show.py beat {n}"', "Enter", "Sleep 500ms", "Show", "Sleep 2.2s"]
    else:
        arg = n if kind == "shot" else kind
        hold = "3s" if kind == "shot" else "6s"
        body = ["Hide", f'Type "clear; python3 demo/show.py {arg}"', "Enter", "Sleep 300ms", "Show", "Wait+Screen /· · ·/", f"Sleep {hold}"]
    return "\n".join(head + body) + "\n"


def main():
    name, screens = sys.argv[1], sys.argv[2:]
    OUT.mkdir(exist_ok=True)
    parts = []
    for i, screen in enumerate(screens):
        part = OUT / f"seg-{i:02d}.mp4"
        tape_file = OUT / f"seg-{i:02d}.tape"
        tape_file.write_text(tape(screen, part.relative_to(HERE.parent)))
        subprocess.run(["vhs", str(tape_file)], cwd=HERE.parent, check=True, capture_output=True)
        tape_file.unlink()
        parts.append(part)
    inputs = [a for p in parts for a in ("-i", str(p))]
    joined = "".join(f"[{i}:v]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", joined, "-map", "[v]", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-r", "25", str(OUT / f"{name}.mp4")], check=True)
    for p in parts:
        p.unlink()
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(OUT / f"{name}.mp4")], capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main()
