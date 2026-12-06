"""Set each highlight's hold from reading speed, from the text it boxes as it will render, and (for placeholder
cue files) lay the highlights back to back. Prints the table: shot, highlight, boxed text, words, kind, hold.
    COLUMNS=113 LINES=34 python3 demo/cue_holds.py [--write]
A shot with a person's message also gets a `prompt` box (the message, boxed while the shot builds), held the same way;
a cue's `prompt_lines` (substrings) boxes only the person's lines that contain one of them.
Cue files with a "timing" key are timed by the narration (demo/narration_cues.py): printed for comparison, never written.
Plain words at 3 a second, code / paths / keys at 2 a second, plus 0.5 s to find the box, at least 2.5 s.
"""
import contextlib
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], "1", "--stills"] + sys.argv[1:]
sys.path.insert(0, str(HERE))
import show  # noqa: E402

CODE = re.compile(r"[/`=_(){}\[\]<>|$*\\\\:\"']|\.\w|\w\.\w|\d|^[-+]\w|[a-z][A-Z]")


def kind(word):
    return "code" if CODE.search(word) else "plain"


def hold(lines):
    """(hold, words, plain, code) for a box over these screen lines."""
    words = " ".join(lines).split()
    code = sum(kind(w) == "code" for w in words)
    plain = len(words) - code
    return round(max(2.5, 0.5 + plain / 3 + code / 2), 1), len(words), plain, code


def main():
    write = "--write" in sys.argv
    shots = json.loads((show.RUNS / "shots.json").read_text())
    for n, data in enumerate(shots, start=1):
        path = HERE / "cues" / f"shot-{n:02d}.json"
        if not path.exists():
            continue
        cue = json.loads(path.read_text())
        show.SCREEN.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            show.shot(data, {"beat": 2.2, "highlights": [], "hold_after_build": 0, "prompt_lines": cue.get("prompt_lines")})
        plains = [show.ANSI.sub("", l) for l in show.SCREEN]
        t = 0.0
        prompt = show.prompt_lines()  # prompt first: the person's message, boxed from the moment it appears
        if prompt:
            seconds, words, plain, code = hold(prompt)
            cue["prompt"] = {"hold": seconds, "lines": prompt}
            t = seconds
            print(f"shot-{n:02d}\tprompt\t{words} words ({plain} plain, {code} code)\thold {seconds}s\t| " + " / ".join(prompt))
        else:
            cue.pop("prompt", None)
        for k, h in enumerate(cue["highlights"], start=1):
            boxed = [p.strip() for i, p in enumerate(plains) if i and p.strip() and any(x in p for x in h["lines"])]
            h["hold"], words, plain, code = hold(boxed)
            if "placeholder" in cue:
                h["start"] = round(t, 1)
                t += h["hold"]
            print(f"shot-{n:02d}\th{k}\t{words} words ({plain} plain, {code} code)\thold {h['hold']}s\t| " + " / ".join(boxed))
        if write and "timing" not in cue:  # narration-timed cue files (demo/narration_cues.py) keep their holds
            path.write_text(json.dumps(cue, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
