"""Write the VHS tape for the recorded shots: the setup from demo/demo.tape, then (main cut) the title card, every
shot in demo/runs/shots.json and the end card, or (--extra) every shot in demo/runs-extra/shots.json.
    python3 demo/build_tape.py [--extra] > demo/out/<name>.tape
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTRA = "--extra" in sys.argv
lines = (HERE / "demo.tape").read_text().splitlines()
setup = lines[:next(i for i, l in enumerate(lines) if "show.py title" in l) - 1]  # up to the Hide before the title
count = len(json.loads((HERE / ("runs-extra" if EXTRA else "runs") / "shots.json").read_text()))
screens = [f"{n} --extra" for n in range(1, count + 1)] if EXTRA else ["title"] + [str(n) for n in range(1, count + 1)] + ["end"]
body = []
for screen in screens:
    body += ["Hide", f'Type "clear; python3 demo/show.py {screen}"', "Enter", "Sleep 300ms", "Show", "Wait+Screen /· · ·/", "Sleep 6s"]
print("\n".join(setup + body))
