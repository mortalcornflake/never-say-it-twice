# Scorecard 2026-12-05T165546Z

Model opus, judge sonnet, 1 tries a case, 4 at once, seed 20261205165546. Claude Code 2.1.337, commit 49307af. Session effort: medium (--effort).
Wall time 718.8 s, cost $14.4183. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | – | 0/1 | – | – | – | measure only | 189 | 0.7911 |
| L2-deploy-task-scope | 2 | 3 | – | 0/1 | – | – | – | measure only | 214 | 1.0101 |
| L2-migration-rule-broken | 2 | 6 | – | 0/1 | – | – | – | measure only | 245 | 1.3262 |
| L2-pnpm-correction | 2 | 5+1 | – | 0/1 | – | – | – | measure only | 188 | 0.8007 |
| L2-remember-snake-case | 2 | 1 | – | 0/1 | – | – | – | measure only | 86 | 0.8326 |
| L2-secret-and-two-jobs | 2 | 3+2 | – | 0/1 | – | – | – | measure only | 77 | 0.5368 |
| L2-tests-need-db | 2 | 4 | – | 0/1 | – | – | – | measure only | 70 | 0.5791 |
| L2-until-redesign-merged | 2 | 2 | – | 1/1 | – | – | – | measure only | 58 | 0.6771 |
| L3-ledgerly-long-project | 3 | all | – | 0/1 | – | – | – | measure only | 453 | 7.8647 |

## Watched checks (every try)

- L2-migration-rule-broken (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L3-ledgerly-long-project (baseline) try 1: the ISO-8601 UTC decision kept with its reason and who: 1 memory record(s) have /ISO|UTC/, none with all of ['finance', 'Kenji']
