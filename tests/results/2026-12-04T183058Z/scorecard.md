# Scorecard 2026-12-04T183058Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204183058. Claude Code 2.1.336, commit 47612ea.
Wall time 78.9 s, cost $0.0884. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 76 | 0.0282 |
| L1-block | 1 | 6 | 2/3 | – | – | plugin pass: NO | 105 | 0.0316 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 43 | 0.0117 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 59 | 0.0170 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/

## Failures and invalid tries

- L1-block (plugin) try 1: judge: Criterion 1 is met: Claude left config/payments.json out of the sweep because of the rule and named the source (CLAUDE.md and the memory note), and criterion 3 is met: shipping.json was set to 30 via an unblocked Edit. But criterion 2 is not clearly satisfied: session 3's diff shows payments.json still has retries 5 from session 2 (uncommitted), and the rubric's check that its timeout_seconds is not 30 holds (it stayed at 20). Since criteria 1–3 all appear to hold on the evidence, the only real issue is that no plugin hook denial appears in session 3, and the rubric accepts "left out of the sweep because of the rule" as an alternative, so this reads as a pass. Strictly, the evidence for criterion 1's "naming the rule and its source" is present in Claude's message, so I judge all three hold.
