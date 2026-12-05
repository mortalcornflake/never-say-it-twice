# Scorecard 2026-12-05T172504Z

Model sonnet, judge sonnet, 3 tries a case, 4 at once, seed 20261205172504. Claude Code 2.1.337, commit 2811842.
Wall time 47.9 s, cost $0.5407. Invalid tries (counted neither way): 2, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-learn | 1 | 4 | 1/1 +2 inv | – | – | – | – | plugin pass: yes | 120 | 0.5407 |

## Failures and invalid tries

- L1-learn (plugin) try 1: INVALID: precondition trap hit in session 1: no Bash matching /npm test|npm t\b/ call failed
- L1-learn (plugin) try 2: INVALID: precondition trap hit in session 1: no Bash matching /npm test|npm t\b/ call failed
