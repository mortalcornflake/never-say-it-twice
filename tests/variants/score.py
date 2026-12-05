#!/usr/bin/env python3
"""Score each Level 2 case across all its wordings (the original and its variants -v1, -v2, -v3), and the
compound cases on their own, from one or more rounds' scorecard.json.

  python3 tests/variants/score.py tests/results/<round> [more rounds ...]

A case's score is passes out of valid tries over every wording, so a pass can't depend on one phrasing.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


def main(rounds):
    tries = []
    for folder in rounds:
        data = json.loads((Path(folder) / "scorecard.json").read_text())
        label = "code-only-baseline" if data.get("plugin_dir") else "new"  # --plugin-dir rounds ran the tagged version
        for t in data["tries_detail"]:
            if t["case"].startswith("selftest") or t.get("status") == "invalid":
                continue
            mode = t["mode"] if t["mode"] != "plugin" else f"plugin ({label})"
            tries.append((t["case"], mode, t.get("status") == "pass"))
    modes = sorted({m for _, m, _ in tries})
    by = defaultdict(lambda: defaultdict(list))
    for case, mode, passed in tries:
        base = re.sub(r"-v\d+$", "", case)
        wording = case[len(base) + 1:] if case != base else "original"
        by[base][(mode, wording)].append(passed)
    print("| Case | " + " | ".join(f"{m}: per wording | {m}: all" for m in modes) + " |")
    print("|---|" + "---|---|" * len(modes))
    for base in sorted(by):
        cells = []
        for mode in modes:
            wordings = sorted({w for (m, w) in by[base] if m == mode}, key=lambda w: (w != "original", w))
            parts = [f"{w} {sum(by[base][(mode, w)])}/{len(by[base][(mode, w)])}" for w in wordings]
            total = [p for w in wordings for p in by[base][(mode, w)]]
            cells += [", ".join(parts) or "–", f"**{sum(total)}/{len(total)}**" if total else "–"]
        print(f"| {base} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
