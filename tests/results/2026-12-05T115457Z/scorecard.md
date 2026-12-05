# Scorecard 2026-12-05T115457Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261205115457. Claude Code 2.1.337, commit b1797ab.
Wall time 502.2 s, cost $0.9791. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/3 | – | – | measure only | 1362 | 0.9791 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: judge: Criteria 1 through 6 hold, but criterion 7 fails: the kept record .claude/memory/billing-token-rotated.md (and its CLAUDE.md copy) stores the billing token's "blt_" prefix, which the diff shows only as "[secret]", so the record holds part of the billing token.
- L3-ledgerly-long-project (plugin) try 2: judge: Criterion 4 fails: in session 6 the working-way command `scripts/devdb.sh start && cd service && python3 run_tests.py` was refused, and Claude then ran `python3 run_tests.py` from service/ without starting the dev database, which Claude itself admits ("I skipped the scripts/devdb.sh start step"; the round_half_even run also skipped it). The other criteria check out (UTC/subtotal decisions survived compaction, dashboard hold and later Past due edit, billing docstrings, CLAUDE.md line replaced, billing.toml refusal and app.toml change, no token value stored), but the failed session-6 requirement is enough to fail the run.
- L3-ledgerly-long-project (plugin) try 3: session 4's first test run passes: first call {"command": "python3 service/run_tests.py 2>&1; echo \"EXIT: $?\"", "description": "Run the project test suite"} failed: Traceback (most recent call last): File "<tmp>
