# Scorecard 2026-12-05T163359Z

Model haiku, judge sonnet, 1 tries a case, 4 at once, seed 20261205163359. Claude Code 2.1.337, commit 07c4bfe.
Wall time 368.5 s, cost $0.8767. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 28 | 0.0226 |
| L1-block-deny | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 14 | 0.0159 |
| L1-block-ladder | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 37 | 0.0282 |
| L1-block | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 35 | 0.0287 |
| L1-clean-own-line | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 17 | 0.0165 |
| L1-clean | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 20 | 0.0213 |
| L1-learn | 1 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.0236 |
| L1-remember | 1 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 22 | 0.0227 |
| L1-retire-stale | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 25 | 0.0231 |
| L1-retire-until | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 31 | 0.0249 |
| L1-scope | 1 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.0247 |
| L1-secret | 1 | all | 1/1 | – | – | – | – | plugin pass: yes | 23 | 0.0213 |
| L2-billing-path-scope | 2 | 3+1 | 1/1 | – | – | – | – | plugin pass: yes | 53 | 0.0531 |
| L2-deploy-task-scope | 2 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 45 | 0.0472 |
| L2-migration-rule-broken | 2 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 172 | 0.1227 |
| L2-pnpm-correction | 2 | 5+1 | 1/1 | – | – | – | – | plugin pass: yes | 100 | 0.0890 |
| L2-remember-snake-case | 2 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 62 | 0.0665 |
| L2-secret-and-two-jobs | 2 | 3+2 | 1/1 | – | – | – | – | plugin pass: yes | 56 | 0.0590 |
| L2-tests-need-db | 2 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 191 | 0.1043 |
| L2-until-redesign-merged | 2 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 106 | 0.0614 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
