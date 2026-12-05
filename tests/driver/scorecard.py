"""Write a round's scorecard as Markdown and JSON, in tests/results/<UTC time>/.

The scorecards are committed, so the trend over rounds is the evidence. They never hold a secret
(each try's fake secret values are blanked) or a temp path. Raw streams sit next to them in raw/,
which git ignores.
"""
import json
from pathlib import Path
import re
import subprocess

from .round import REPO


def write(round_):
    out_dir, opts = round_["out_dir"], round_["options"]
    rows = summarise(round_)
    secrets = [s for t in round_["tries"] for s in t.pop("secrets", [])]
    data = {
        "round": round_["stamp"],
        "model": opts["model"], "judge_model": opts["judge_model"] if opts["judge"] else None,
        "tries": opts["tries"], "parallel": opts["parallel"], "seed": opts["seed"],
        "claude_code": version(), "commit": commit(), "plugin_dir": opts.get("plugin_dir"), "effort": opts.get("effort"),
        "wall_seconds": round_["seconds"],
        "cost_usd": round(sum(t["cost"] for t in round_["tries"]), 4),
        "cases": rows, "tries_detail": round_["tries"],
    }
    text = clean(json.dumps(data, indent=2, default=str), secrets)
    (out_dir / "scorecard.json").write_text(text + "\n")
    (out_dir / "scorecard.md").write_text(clean(markdown(data), secrets))
    return data


def summarise(round_):
    rows = []
    for case in round_["cases"]:
        row = {"case": case["id"], "title": case.get("title", ""), "level": case.get("level", ""),
               "job": case.get("job", ""), "expect": case["expect"], "note": case.get("note", ""),
               "modes": {}}
        for mode in case["modes"] + ["baseline-automem", "plugin-automem"]:
            tries = [t for t in round_["tries"] if t["case"] == case["id"] and t["mode"] == mode]
            if not tries:
                continue
            valid = [t for t in tries if t["status"] != "invalid"]
            passed = sum(t["status"] == "pass" for t in valid)
            # `expect` is the target with a plugin (the real one, or a self-test's stub); the baseline
            # is only measured, unless the case says otherwise with `expect_baseline`.
            expect = case.get("expect_baseline", "measure") if mode.startswith("baseline") else case["expect"]
            row["modes"][mode] = {
                "passed": passed, "of": len(valid), "invalid": len(tries) - len(valid),
                "reruns": sum(1 for t in tries if t.get("rerun_after")),
                "driver_errors": sum(1 for t in tries if t.get("driver_error")),
                "as_expected": bool(valid) and {"pass": passed == len(valid), "fail": passed == 0}.get(expect, True),
                "expect": expect,
                "seconds": round(sum(t["seconds"] for t in tries), 1),
                "cost_usd": round(sum(t["cost"] for t in tries), 4),
                "failures": [f"try {t['try']}: {reason(t)}" for t in tries if t["status"] != "pass"],
            }
        rows.append(row)
    return rows


def reason(try_):
    """One line: the first thing that went wrong, or why the try was invalid."""
    if try_["status"] == "invalid":
        return f"INVALID: {try_['invalid_reason']}"
    if try_.get("driver_error"):
        return f"DRIVER ERROR (the test harness broke, not the plugin): {try_['error']}"
    if try_.get("error"):
        return try_["error"]
    failed = next(c for c in try_["checks"] if not c["passed"])
    return f"{failed['check']}: {failed['reason']}"


def markdown(data):
    invalid = sum(m["invalid"] for row in data["cases"] for m in row["modes"].values())
    reruns = sum(m["reruns"] for row in data["cases"] for m in row["modes"].values())
    lines = [
        f"# Scorecard {data['round']}",
        "",
        f"Model {data['model']}, judge {data['judge_model'] or 'off'}, {data['tries']} tries a case, "
        f"{data['parallel']} at once, seed {data['seed']}. Claude Code {data['claude_code']}, commit {data['commit']}."
        + (f" Plugin side run from {Path(data['plugin_dir']).name} (not solution/)." if data.get("plugin_dir") else "")
        + (f" Session effort: {data['effort']} (--effort)." if data.get("effort") else ""),
        f"Wall time {data['wall_seconds']} s, cost ${data['cost_usd']:.4f}. "
        f"Invalid tries (counted neither way): {invalid}, after {reruns} re-run(s).",
        "",
        "A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, "
        "not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.",
        "",
        "| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in data["cases"]:
        modes = row["modes"]

        def cell(m):
            if m not in modes:
                return "–"
            inv = f" +{modes[m]['invalid']} inv" if modes[m]["invalid"] else ""
            drv = f" ({modes[m]['driver_errors']} driver error)" if modes[m]["driver_errors"] else ""
            return f"{modes[m]['passed']}/{modes[m]['of']}{inv}{drv}"
        lines.append(
            f"| {row['case']} | {row['level']} | {row['job']} | {cell('plugin')} | {cell('baseline')} | "
            f"{cell('baseline-automem')} | {cell('plugin-automem')} | {cell('stub')} | {expectation(modes)} | "
            f"{sum(m['seconds'] for m in modes.values()):.0f} | {sum(m['cost_usd'] for m in modes.values()):.4f} |")
    notes = [f"- **{row['case']}:** {row['note']}" for row in data["cases"] if row["note"]]
    if notes:
        lines += ["", "## Notes", ""] + notes
    watched = [f"- {t['case']} ({t['mode']}) try {t['try']}: {c['check']}: {c['reason']}"
               for t in data["tries_detail"] for c in t.get("checks", []) if c.get("watch")]
    if watched:
        lines += ["", "## Watched checks (every try)", ""] + watched
    failures = [(row["case"], mode, f) for row in data["cases"] for mode, m in row["modes"].items()
                for f in m["failures"]]
    if failures:
        lines += ["", "## Failures and invalid tries", ""]
        lines += [f"- {case} ({mode}) {f}" for case, mode, f in failures]
    return "\n".join(lines) + "\n"


def expectation(modes):
    """E.g. "plugin pass: NO; baseline fail: yes". Measure-only modes are left out."""
    parts = [f"{mode} {m['expect']}: {'yes' if m['as_expected'] else 'NO'}"
             for mode, m in modes.items() if m["expect"] != "measure"]
    return "; ".join(parts) or "measure only"


def clean(text, secrets):
    """Blank fake secrets and temp paths, so a committed scorecard holds neither."""
    for secret in secrets:
        text = text.replace(secret, "[secret]")
    text = re.sub(r"(/private)?/var/folders/[^\s\"']+", "<tmp>", text)
    return re.sub(r"/(Users|home)/[^/\s\"']+", "~", text)


def version():
    try:
        return subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30).stdout.split()[0]
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return "unknown"


def commit():
    """The repo's commit, marked if anything (bar results and the work log) was uncommitted."""
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", ".", ":(exclude)tests/results", ":(exclude).worklog"],
                           cwd=REPO, capture_output=True, text=True).stdout.strip()
    return head + ("+uncommitted changes" if dirty else "")
