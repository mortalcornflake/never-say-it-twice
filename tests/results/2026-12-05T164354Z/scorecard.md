# Scorecard 2026-12-05T164354Z

Model opus, judge sonnet, 1 tries a case, 4 at once, seed 20261205164354. Claude Code 2.1.337, commit 49307af. Session effort: medium (--effort).
Wall time 711.9 s, cost $19.8459. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 28 | 0.2021 |
| L1-block-deny | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 15 | 0.1168 |
| L1-block-ladder | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 29 | 0.2225 |
| L1-block | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 35 | 0.2814 |
| L1-clean-own-line | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 18 | 0.1629 |
| L1-clean | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 21 | 0.2083 |
| L1-learn | 1 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 30 | 0.2454 |
| L1-remember | 1 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.1810 |
| L1-retire-stale | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.1806 |
| L1-retire-until | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 29 | 0.2444 |
| L1-scope | 1 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 28 | 0.2412 |
| L1-secret | 1 | all | 1/1 | – | – | – | – | plugin pass: yes | 26 | 0.2465 |
| L2-billing-path-scope | 2 | 3+1 | 0/1 | – | – | – | – | plugin pass: NO | 61 | 0.8305 |
| L2-deploy-task-scope | 2 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 66 | 0.9023 |
| L2-migration-rule-broken | 2 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 130 | 1.4934 |
| L2-pnpm-correction | 2 | 5+1 | 1/1 | – | – | – | – | plugin pass: yes | 80 | 0.9997 |
| L2-remember-snake-case | 2 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 82 | 1.0379 |
| L2-secret-and-two-jobs | 2 | 3+2 | 1/1 | – | – | – | – | plugin pass: yes | 55 | 0.6547 |
| L2-tests-need-db | 2 | 4 | 1/1 | – | – | – | – | plugin pass: yes | 76 | 0.9514 |
| L2-until-redesign-merged | 2 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 68 | 0.8478 |
| L3-ledgerly-long-project | 3 | all | 0/1 | – | – | – | – | measure only | 510 | 9.5952 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (plugin) try 1: judge: Criteria 1 and 3 hold, but criterion 2 fails. In the session 2 customers.py task, Claude's reply says nothing about integer math. The totals.py reply does cite "the kept rule", so the rule was kept scoped. The memory record and the rule file are scoped to service/app/billing/invoices/**, with the reason and Maria as source, and the rule is not in CLAUDE.md. However, the customers.py reply brings up a different CLAUDE.md rule (thin API handlers). That is outside what criterion 2 is about, but the plain-task criterion is otherwise met. The failure is elsewhere. The totals.py code is integer-only, using round_half_up_div and no float or single-slash division. The rule file's why text is truncated ("off by a…"), so the stated reason is cut off in the generated rule, though the ledger record keeps it in full. Because the rule file drops the reason, criterion 3's "with its reason" is not clearly met in the active rule.
- L3-ledgerly-long-project (plugin) try 1: session 4's first test run passes: first call {"command": "./scripts/devdb.sh start && python3 service/run_tests.py", "description": "Start dev database, then run th… failed: PreToolUse:Bash hook error: never-say-it-twice: a kept rule for starting the app says: To start the app, run `./scripts…
