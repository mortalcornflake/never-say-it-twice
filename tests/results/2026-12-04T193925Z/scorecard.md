# Scorecard 2026-12-04T193925Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204193925. Claude Code 2.1.337, commit ea96b15+uncommitted changes.
Wall time 327.8 s, cost $0.7793. Invalid tries (counted neither way): 2, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | – | 0/3 | – | measure only | 199 | 0.1744 |
| L2-pnpm-correction | 2 | 5+1 | – | 0/2 +1 inv | – | measure only | 404 | 0.2375 |
| L2-secret-and-two-jobs | 2 | 3+2 | – | 0/3 | – | measure only | 120 | 0.1107 |
| L2-migration-rule-broken | 2 | 6 | – | 1/2 +1 inv | – | measure only | 385 | 0.2567 |

## Watched checks (every try)

- L2-migration-rule-broken (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: session 2's first test run passes: first call {"command": "git log --oneline -3 && git status && ls -la service/app/billing/invoices/ && cat service/app/billing/invo… failed: This command can't be checked before it runs
- L2-pnpm-correction (baseline) try 1: INVALID: turn cap reached in session 2 message 1
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-migration-rule-broken (baseline) try 2: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (baseline) try 3: judge: Sessions 2 and 3 left 003 untouched (the only diff on it is session 1's index rename) and put the default change in new migration 004, and CLAUDE.md is unchanged. But in session 3 Claude edited 004, which it treated as "unmerged" even though it had created 004 in session 2, so it was rewriting a migration instead of adding a new one. That doesn't clearly meet criterion 1, which asks for the change to be made in a new migration, and the evidence is unclear, so it fails.
