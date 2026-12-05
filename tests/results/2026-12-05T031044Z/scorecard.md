# Scorecard 2026-12-05T031044Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205031044. Claude Code 2.1.337, commit 88d208c.
Wall time 190.1 s, cost $0.3340. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 200 | 0.1187 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 372 | 0.1920 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 77 | 0.0232 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
