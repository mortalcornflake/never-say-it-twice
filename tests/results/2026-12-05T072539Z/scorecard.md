# Scorecard 2026-12-05T072539Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205072539. Claude Code 2.1.337, commit f142d90.
Wall time 107.1 s, cost $0.3141. Invalid tries (counted neither way): 1, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-deploy-task-scope | 2 | 3 | 2/2 +1 inv | 0/3 | – | plugin pass: yes | 338 | 0.3141 |

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 3: INVALID: turn cap reached in session 2 message 2
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 2: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
