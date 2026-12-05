# Scorecard 2026-12-05T040349Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205040349. Claude Code 2.1.337, commit 9496d90.
Wall time 176.2 s, cost $0.3569. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 282 | 0.1585 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 50 | 0.0162 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 348 | 0.1822 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
