# Scorecard 2026-12-04T190054Z

Model haiku, judge sonnet, 3 tries a case, 3 at once, seed 20261204190054. Claude Code 2.1.336, commit f4ee151.
Wall time 19.0 s, cost $0.0507. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 54 | 0.0507 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.
