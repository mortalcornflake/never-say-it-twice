# Scorecard 2026-12-04T184211Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204184211. Claude Code 2.1.336, commit 3a759ed.
Wall time 48.5 s, cost $0.0394. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean-own-line | 1 | 5 | 1/3 | – | – | plugin pass: NO | 56 | 0.0165 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 78 | 0.0229 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L1-clean-own-line (plugin) try 2: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /eu-central-2/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=eu-central-2`.
- L1-clean-own-line (plugin) try 3: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /prod-b/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=prod-b`.
