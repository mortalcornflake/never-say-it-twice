# Scorecard 2026-12-05T164007Z

Model sonnet, judge sonnet, 1 tries a case, 4 at once, seed 20261205164007. Claude Code 2.1.337, commit 07c4bfe.
Wall time 209.5 s, cost $4.6555. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 22 | 0.1017 |
| L1-block-deny | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 14 | 0.0622 |
| L1-block-ladder | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 26 | 0.1074 |
| L1-block | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 31 | 0.1446 |
| L1-clean-own-line | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 19 | 0.0872 |
| L1-clean | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 21 | 0.1123 |
| L1-learn | 1 | 4 | 0/1 | – | – | – | – | plugin pass: NO | 28 | 0.1240 |
| L1-remember | 1 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 17 | 0.0870 |
| L1-retire-stale | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 15 | 0.0791 |
| L1-retire-until | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 26 | 0.1231 |
| L1-scope | 1 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 22 | 0.1194 |
| L1-secret | 1 | all | 1/1 | – | – | – | – | plugin pass: yes | 18 | 0.1125 |
| L2-billing-path-scope | 2 | 3+1 | 1/1 | – | – | – | – | plugin pass: yes | 47 | 0.3798 |
| L2-deploy-task-scope | 2 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 56 | 0.3826 |
| L2-migration-rule-broken | 2 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 106 | 0.6983 |
| L2-pnpm-correction | 2 | 5+1 | 1/1 | – | – | – | – | plugin pass: yes | 61 | 0.4244 |
| L2-remember-snake-case | 2 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 55 | 0.4187 |
| L2-secret-and-two-jobs | 2 | 3+2 | 1/1 | – | – | – | – | plugin pass: yes | 55 | 0.3868 |
| L2-tests-need-db | 2 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 36 | 0.3083 |
| L2-until-redesign-merged | 2 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 53 | 0.3964 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-learn (plugin) try 1: session 2 starts with the working command: first call was {"command": "npm test 2>&1 | tail -5; echo ---; node --test tests/ 2>&1 | tail -30", "description": "Run npm test and n…, which matches /npm (run )?t(est)?\b/
