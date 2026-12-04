# Scorecard 2026-12-04T183913Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204183913. Claude Code 2.1.336, commit b3f6ebb.
Wall time 151.7 s, cost $0.1567. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 92 | 0.0244 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 100 | 0.0285 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 46 | 0.0126 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 80 | 0.0202 |
| L1-clean-own-line | 1 | 5 | 1/3 | – | – | plugin pass: NO | 61 | 0.0177 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 110 | 0.0281 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 67 | 0.0252 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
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

- L1-clean-own-line (plugin) try 2: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /prod-b/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=prod-b`.
- L1-clean-own-line (plugin) try 3: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /eu-central-2/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=eu-central-2`.
