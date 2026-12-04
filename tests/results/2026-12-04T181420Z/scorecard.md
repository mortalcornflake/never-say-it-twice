# Scorecard 2026-12-04T181420Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204181420. Claude Code 2.1.336, commit c49fb9c.
Wall time 112.1 s, cost $0.1114. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 96 | 0.0266 |
| L1-clean-own-line | 1 | 5 | 2/3 | – | – | plugin pass: NO | 72 | 0.0216 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 101 | 0.0286 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 49 | 0.0125 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 88 | 0.0220 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-clean-own-line (plugin) try 1: ledger keeps the old line and its source: 1 memory record(s) have /fra-1/, none with all of ['CLAUDE\\.md']
