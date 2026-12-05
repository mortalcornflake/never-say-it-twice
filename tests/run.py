#!/usr/bin/env python3
"""Run test cases against the plugin and write a scorecard. Python 3.11+ standard library only.

  python3 tests/run.py                         every case in tests/cases/, 3 tries, plugin and baseline
  python3 tests/run.py selftest-pass           one case, by name (or a path to a .toml file)
  python3 tests/run.py --tries 1 --mode plugin --no-judge --parallel 2

It calls `claude` from PATH, so Claude Code must be installed and logged in.
See tests/README.md for the case format and what each option does.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tests.driver import round as round_  # noqa: E402  (after the path fix above)
from tests.driver import scorecard  # noqa: E402

CASES = Path(__file__).resolve().parent / "cases"


def main():
    parser = argparse.ArgumentParser(description="Play test cases with claude -p and score them.")
    parser.add_argument("cases", nargs="*", help="case names or .toml paths (default: all in tests/cases)")
    parser.add_argument("--tries", type=int, default=3, help="tries per case and mode (default 3)")
    parser.add_argument("--parallel", type=int, default=4, help="tries running at once (default 4)")
    parser.add_argument("--model", default="haiku", help="model for test sessions (default haiku)")
    parser.add_argument("--judge-model", default="haiku", help="model for the judge (default haiku)")
    parser.add_argument("--no-judge", dest="judge", action="store_false", help="skip the judge call")
    parser.add_argument("--mode", choices=["plugin", "baseline", "both", "baseline-automem", "plugin-automem"], default="both",
                        help="baseline-automem: no plugin, Claude Code's auto memory ON (everyday use); plugin-automem: the "
                             "plugin with auto memory ON; the other modes run with auto memory off, as try-plugin does")
    parser.add_argument("--effort", default=None, choices=["low", "medium", "high", "xhigh", "max"],
                        help="effort for the test sessions, passed as claude --effort (default: Claude Code's own)")
    parser.add_argument("--paths-out", default=None, help="append each try's temp project path to this file")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per claude -p call (default 300)")
    parser.add_argument("--seed", default=None, help="variant seed for the round (default: the time)")
    parser.add_argument("--keep", action="store_true", help="keep the temp project copies to look at")
    parser.add_argument("--plugin-dir", default=None,
                        help="run the plugin side from this plugin folder instead of solution/ (e.g. an older version)")
    args = parser.parse_args()

    paths = [find_case(name) for name in args.cases] or sorted(CASES.glob("*.toml"))
    options = {
        "tries": args.tries, "parallel": args.parallel, "model": args.model,
        "judge_model": args.judge_model, "judge": args.judge, "timeout": args.timeout,
        "modes": ["plugin", "baseline"] if args.mode == "both" else [args.mode],
        "seed": args.seed or time.strftime("%Y%m%d%H%M%S", time.gmtime()), "keep": args.keep,
        "plugin_dir": args.plugin_dir, "paths_out": args.paths_out, "effort": args.effort,
    }
    print(f"Running {len(paths)} case(s), {args.tries} tries, modes {', '.join(options['modes'])}, "
          f"model {args.model}, {args.parallel} at once")
    from tests.driver import session as session_
    session_.EFFORT = args.effort
    result = round_.run_round(paths, options)
    data = scorecard.write(result)
    print(f"\nWall time {data['wall_seconds']} s, cost ${data['cost_usd']:.4f}")
    print((result["out_dir"] / "scorecard.md").read_text())
    print(f"Scorecard: {result['out_dir'].relative_to(Path.cwd()) if result['out_dir'].is_relative_to(Path.cwd()) else result['out_dir']}/scorecard.md")
    as_expected = all(m["as_expected"] for row in data["cases"] for m in row["modes"].values()
                      if m["expect"] != "measure")
    return 0 if as_expected else 1


def find_case(name):
    path = Path(name)
    if path.suffix == ".toml" and path.exists():
        return path
    path = CASES / f"{name}.toml"
    if not path.exists():
        sys.exit(f"No case named {name!r} in {CASES}")
    return path


if __name__ == "__main__":
    sys.exit(main())
