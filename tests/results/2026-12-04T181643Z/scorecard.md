# Scorecard 2026-12-04T181643Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261204181643. Claude Code 2.1.336, commit 34ffa79.
Wall time 33.2 s, cost $0.0214. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 70 | 0.0214 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.
