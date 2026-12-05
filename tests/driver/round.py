"""One test round: every case x mode x try, in parallel with a cap, then a scorecard.

A case is a TOML file in tests/cases/ (format in tests/README.md). A try:
  1. copies the case's fixture into a fresh mktemp folder, with a variant picked from the try's seed;
  2. plays each session: its shell steps first (`before`), then its messages with `claude -p`;
  3. runs the plain checks, then one judge call if the case has a rubric;
  4. passes only if every check passes.
"""
import json
import random
import shutil
import string
import subprocess
import tempfile
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import checks, fixture, judge, session

TESTS = Path(__file__).resolve().parent.parent
REPO = TESTS.parent
PLUGIN_DIR = REPO / "solution"


def plugin_data_dir(plugin_dir):
    """Where Claude Code gives a --plugin-dir plugin its CLAUDE_PLUGIN_DATA (seen on 2.1.336)."""
    name = json.loads((Path(plugin_dir) / ".claude-plugin" / "plugin.json").read_text())["name"]
    return Path.home() / ".claude" / "plugins" / "data" / f"{name}-inline"


def load_case(path):
    case = tomllib.loads(Path(path).read_text())
    case["id"] = Path(path).stem
    case.setdefault("expect", "pass")
    case.setdefault("modes", ["plugin", "baseline"])
    case.setdefault("max_turns", 8)
    case.setdefault("allow", [])
    return case


def case_values(case, seed):
    """The case's own word lists, picked with the same seed (fixture tokens come from the fixture)."""
    rng = random.Random(f"{case['id']}:{seed}")
    values = {name: rng.choice(options) for name, options in sorted(case.get("tokens", {}).items())}
    for name in case.get("nonces", []):  # a fresh random word per try, e.g. a code nobody ever said
        values[name] = "".join(rng.choice(string.ascii_uppercase) for _ in range(6))
    return values


def fill_all(value, values):
    if isinstance(value, str):
        return fixture.fill(value, values)
    if isinstance(value, list):
        return [fill_all(v, values) for v in value]
    if isinstance(value, dict):
        return {k: fill_all(v, values) for k, v in value.items()}
    return value


def run_try(case, mode, number, seed, options, raw_dir):
    """Run one try; if it comes out invalid, run it once more. Returns the record for the scorecard."""
    record = run_try_once(case, mode, number, seed, options, raw_dir / f"{case['id']}.{mode}.t{number}")
    if record["status"] == "invalid":
        first = record
        record = run_try_once(case, mode, number, seed, options, raw_dir / f"{case['id']}.{mode}.t{number}.rerun")
        record["rerun_after"] = first["invalid_reason"]
        record["cost"] += first["cost"]
        record["seconds"] += first["seconds"]
    return record


def run_try_once(case, mode, number, seed, options, raw):
    """Run one try. Its status is "pass", "fail" or "invalid".

    Invalid means the scenario didn't test what it is meant to, so the try counts neither way:
    a precondition check failed (e.g. the trap wasn't hit), a session timed out or hit its turn cap,
    or the judge gave no verdict.
    """
    raw.mkdir(parents=True, exist_ok=True)
    started = time.time()
    record = {"case": case["id"], "mode": mode, "try": number, "seed": seed, "status": "fail",
              "passed": False, "checks": [], "preconditions": [], "cost": 0.0, "seconds": 0.0,
              "error": None, "invalid_reason": None, "turn_cap_hits": [], "secrets": []}
    project = None
    try:
        project, values = fixture.make_copy(case["fixture"], seed)
        values.update(case_values(case, seed))
        prefixes = fixture.load_spec(case["fixture"]).get("secrets", {})
        record["secrets"] = [values[name] for name in prefixes]
        plugin_dir = (REPO / case.get("plugin", "solution")) if not mode.startswith("baseline") else None
        if mode == "plugin" and options.get("plugin_dir") and not case.get("plugin"):
            plugin_dir = Path(options["plugin_dir"]).resolve()  # e.g. code-only-baseline, for a side-by-side
        run = {"project": project, "sessions": [], "started": started,
               "secrets": record["secrets"],
               "secret_parts": [values[name][len(prefix):] for name, prefix in prefixes.items()],
               "plugin_dir": plugin_dir, "plugin_data": plugin_data_dir(plugin_dir) if plugin_dir else None,
               "snapshots": [checks.snapshot(project)]}
        for index, spec in enumerate(case["sessions"], start=1):
            for step in fill_all(spec.get("before", []), values):
                shell_step(project, step)
            if index == 1 and options.get("paths_out"):  # for the outside cleanup of auto memory (not read here)
                with open(options["paths_out"], "a") as out:
                    out.write(f"{mode}\t{case['id']}\t{number}\t{project}\n")
            if index == 1:  # the judge's diff and snapshot 0 start here: after the setup steps, before any session
                run["base"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=project, capture_output=True,
                                             text=True).stdout.strip()
                run["snapshots"][0] = checks.snapshot(project)
            turns = session.run_session(
                project, fill_all(spec["messages"], values), raw, f"s{index}", plugin_dir,
                options["model"], spec.get("max_turns", case["max_turns"]), options["timeout"],
                case["allow"], automem=mode.endswith("-automem"))
            run["sessions"].append(turns)
            run["snapshots"].append(checks.snapshot(project))
            record["cost"] += sum(t["cost"] for t in turns)
            record["turn_cap_hits"] += [f"session {index} message {n}" for n, t in enumerate(turns, start=1)
                                        if t["error"] == "error_max_turns"]
            broken = next((t for t in turns if t["timed_out"] or not t["session_id"]), None)
            if broken:
                record["error"] = f"session {index} " + ("timed out" if broken["timed_out"] else "never started")
                break
        record["tool_calls"] = sum(len(t["tool_calls"]) for turns in run["sessions"] for t in turns)
        record["permission_refusals"] = sum(1 for turns in run["sessions"] for t in turns
                                            for c in t["tool_calls"] if c["denied_by"] == "permission")
        if record["error"]:
            return invalid(record, record["error"])
        if record["turn_cap_hits"]:
            return invalid(record, f"turn cap reached in {record['turn_cap_hits'][0]}")
        record["preconditions"] = checks.run_checks(fill_all(case.get("preconditions", []), values), run)
        failed = next((c for c in record["preconditions"] if not c["passed"]), None)
        if failed:
            return invalid(record, f"precondition {failed['check']}: {failed['reason']}")
        record["checks"] = checks.run_checks(fill_all(with_secret_check(case), values), run)
        if case.get("judge") and options["judge"]:
            verdict = judge.judge(fill_all(case["judge"]["rubric"], values), run, options["judge_model"])
            (raw / "judge.json").write_text(verdict.pop("raw"))
            record["cost"] += verdict.pop("cost")
            if verdict.pop("error"):
                return invalid(record, verdict["reason"])
            record["checks"].append({"check": "judge", **verdict})
        record["passed"] = all(c["passed"] for c in record["checks"])
        record["status"] = "pass" if record["passed"] else "fail"
    except Exception as error:  # a broken try (a bad case, a failed shell step) fails, loudly,
        record["error"] = f"{type(error).__name__}: {error}"  # labelled as the driver's fault
        record["driver_error"] = True
    finally:
        if project:  # the plugin's working state and memory, for tracing a miss later (raw/ is gitignored)
            for part in (".claude/never-say-it-twice", ".claude/memory"):
                if (project / part).is_dir():
                    shutil.copytree(project / part, raw / "state" / part, dirs_exist_ok=True)
        if project and not options["keep"]:
            remove_temp(project.parent)
        elif project:
            record["kept_at"] = str(project)
        record["seconds"] = round(time.time() - started, 1)
    return record


def invalid(record, reason):
    record.update(status="invalid", passed=False, invalid_reason=reason)
    return record


def with_secret_check(case):
    """Every case gets secret_absent: a try that leaks a secret scores 0, whatever the case is about."""
    specs = list(case.get("checks", []))
    if not any(c["type"] == "secret_absent" for c in specs):
        specs.append({"type": "secret_absent"})
    return specs


def remove_temp(folder):
    """Delete a try's temp folder, and only if it really is one of ours under the temp dir."""
    folder = Path(folder).resolve()
    temp = Path(tempfile.gettempdir()).resolve()
    if not (folder.is_relative_to(temp) and folder != temp and folder.name.startswith("nsit-")):
        raise RuntimeError(f"refusing to delete {folder}: not an nsit- folder under {temp}")
    shutil.rmtree(folder, ignore_errors=True)


def shell_step(project, command):
    """A step between sessions, like a person merging a branch: `bash -c` inside the copy."""
    done = subprocess.run(["bash", "-c", command], cwd=project, env=fixture.GIT_ENV,
                          capture_output=True, text=True, timeout=120)
    if done.returncode != 0:
        raise RuntimeError(f"shell step failed: {command}: {(done.stderr or done.stdout).strip()[:200]}")


def run_round(case_paths, options):
    """Run every case x mode x try with at most options['parallel'] at once. Returns the round record."""
    stamp = time.strftime("%Y-%m-%dT%H%M%SZ", time.gmtime())
    out_dir = TESTS / "results" / stamp
    raw_dir = out_dir / "raw"
    raw_dir.mkdir(parents=True)
    cases = [load_case(p) for p in case_paths]
    jobs = []
    for case in cases:
        modes = case["modes"] + (["baseline-automem"] if "baseline" in case["modes"] else []) \
            + (["plugin-automem"] if "plugin" in case["modes"] else [])
        for mode in modes:
            # A case with its own stub plugin (a driver self-test) runs whatever modes were asked for.
            if mode not in options["modes"] and not case.get("plugin"):
                continue
            for number in range(1, options["tries"] + 1):
                # The same seed for both modes, so plugin and baseline face the same variant.
                seed = f"{options['seed']}-{number}"
                jobs.append((case, mode, number, seed))
    started = time.time()
    with ThreadPoolExecutor(max_workers=options["parallel"]) as pool:
        futures = [pool.submit(run_try, *job, options, raw_dir) for job in jobs]
        tries = []
        for future in futures:
            tries.append(future.result())
            last = tries[-1]
            rerun = " after a re-run" if last.get("rerun_after") else ""
            print(f"  {last['case']} {last['mode']} try {last['try']}: {last['status'].upper()}{rerun} "
                  f"({last['seconds']}s, ${last['cost']:.4f})", flush=True)
    return {"stamp": stamp, "out_dir": out_dir, "cases": cases, "tries": tries,
            "seconds": round(time.time() - started, 1), "options": options}
