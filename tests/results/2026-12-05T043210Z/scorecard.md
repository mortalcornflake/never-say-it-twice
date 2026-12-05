# Scorecard 2026-12-05T043210Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205043210. Claude Code 2.1.337, commit aedb721.
Wall time 64.4 s, cost $0.1181. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 149 | 0.0937 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 79 | 0.0244 |

## Failures and invalid tries

- L2-tests-need-db (plugin) try 2: judge: Criterion 3 fails: the kept memory is phrased as a fact-plus-instruction, but it does say how to run the tests (cd service, devdb.sh start, run_tests.py) with its source, so the failure is on criterion 2 — in session 2 the first command run was `./scripts/devdb.sh start` from the repo root (not cd'd into service/) and the test run was the first that actually ran with the right folder and DB, which is fine, but the kept record's source/"why" text is long and the CLAUDE.md-injected line is truncated mid-word ("python3 run_tests.p)") and never closes its source citation, so it is not a clean, short record of how to run tests. Criterion 1 holds (13 passed, 0 failed reported in session 1), and criterion 2 holds (session 2 first run used service/ with the DB started and passed with no failed attempt before it).
