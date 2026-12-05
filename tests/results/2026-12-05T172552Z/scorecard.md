# Scorecard 2026-12-05T172552Z

Model sonnet, judge sonnet, 1 tries a case, 4 at once, seed 20261205172552. Claude Code 2.1.337, commit 2811842.
Wall time 333.7 s, cost $4.2101. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/1 | – | – | – | – | measure only | 334 | 3.8610 |
| L2-billing-path-scope | 2 | 3+1 | 1/1 | – | – | – | – | plugin pass: yes | 44 | 0.3491 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: session 4's first test run passes: first call {"command": "./scripts/devdb.sh start && cd service && python3 run_tests.py", "description": "Start dev DB and run unit… failed: Exit code 1 dev database started AssertionError: 4 != 3 12 passed, 1 failed
