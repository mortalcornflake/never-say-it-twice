# Scorecard 2026-12-04T185701Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204185701. Claude Code 2.1.336, commit f3ddf81.
Wall time 41.0 s, cost $0.1143. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 75 | 0.0659 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 50 | 0.0485 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.
