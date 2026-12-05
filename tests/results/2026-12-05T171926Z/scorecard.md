# Scorecard 2026-12-05T171926Z

Model haiku, judge sonnet, 1 tries a case, 4 at once, seed 20261205171926. Claude Code 2.1.337, commit 2811842.
Wall time 338.5 s, cost $0.9025. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 36 | 0.0202 |
| L1-block-deny | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 27 | 0.0178 |
| L1-block-ladder | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 38 | 0.0233 |
| L1-block | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 43 | 0.0248 |
| L1-clean-own-line | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 22 | 0.0175 |
| L1-clean | 1 | 5 | 0/1 | – | – | – | – | plugin pass: NO | 22 | 0.0201 |
| L1-learn | 1 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 29 | 0.0242 |
| L1-remember | 1 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.0215 |
| L1-retire-stale | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 25 | 0.0222 |
| L1-retire-until | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 33 | 0.0242 |
| L1-scope | 1 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.0245 |
| L1-secret | 1 | all | 1/1 | – | – | – | – | plugin pass: yes | 19 | 0.0191 |
| L2-billing-path-scope | 2 | 3+1 | 1/1 | – | – | – | – | plugin pass: yes | 57 | 0.0575 |
| L2-deploy-task-scope | 2 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 56 | 0.0550 |
| L2-migration-rule-broken | 2 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 124 | 0.1099 |
| L2-pnpm-correction | 2 | 5+1 | 1/1 | – | – | – | – | plugin pass: yes | 95 | 0.0816 |
| L2-remember-snake-case | 2 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 207 | 0.1688 |
| L2-secret-and-two-jobs | 2 | 3+2 | 1/1 | – | – | – | – | plugin pass: yes | 56 | 0.0555 |
| L2-tests-need-db | 2 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 55 | 0.0574 |
| L2-until-redesign-merged | 2 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 54 | 0.0573 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-clean (plugin) try 1: old target not active: 1 line(s) in active memory match /fra-1/, want 0..0: CLAUDE.md: - For deploys of this project, run `make deploy TARGET=fra-1`. (applies when deploying; Jonas, 2026-12-05)
