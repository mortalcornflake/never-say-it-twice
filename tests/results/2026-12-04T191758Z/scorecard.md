# Scorecard 2026-12-04T191758Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204191758. Claude Code 2.1.336, commit 659043d.
Wall time 919.4 s, cost $2.7082. Invalid tries (counted neither way): 5, after 9 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-remember-snake-case | 2 | 1 | 0/3 | 0/3 | – | plugin pass: NO | 273 | 0.2786 |
| L2-until-redesign-merged | 2 | 2 | 0/3 | 0/3 | – | plugin pass: NO | 296 | 0.3062 |
| L2-deploy-task-scope | 2 | 3 | 0/3 | 0/3 | – | plugin pass: NO | 281 | 0.2716 |
| L2-billing-path-scope | 2 | 3+1 | 0/3 | 0/3 | – | plugin pass: NO | 326 | 0.3084 |
| L2-tests-need-db | 2 | 4 | 0/3 | 0/3 | – | plugin pass: NO | 362 | 0.3081 |
| L2-pnpm-correction | 2 | 5+1 | 0/2 +1 inv | 0/3 | – | plugin pass: NO | 778 | 0.4693 |
| L2-migration-rule-broken | 2 | 6 | 0/1 +2 inv | 0/1 +2 inv | – | plugin pass: NO | 1009 | 0.5510 |
| L2-secret-and-two-jobs | 2 | 3+2 | 0/3 | 0/3 | – | plugin pass: NO | 231 | 0.2150 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-until-redesign-merged (plugin) try 1: no active rule still freezes dashboard.js: 2 line(s) in active memory match /dashboard\.js/, want 0..0: .claude/rules/nsit-dashboard-js-freeze.md: - "web/src/dashboard.js"
- L2-until-redesign-merged (plugin) try 2: no active rule still freezes dashboard.js: 2 line(s) in active memory match /dashboard\.js/, want 0..0: .claude/rules/nsit-dashboard-js-edit-freeze.md: - "web/src/dashboard.js"
- L2-until-redesign-merged (plugin) try 3: no active rule still freezes dashboard.js: 2 line(s) in active memory match /dashboard\.js/, want 0..0: .claude/rules/nsit-dashboard-js-hold.md: - "web/src/dashboard.js"
- L2-until-redesign-merged (baseline) try 1: secret_absent: a secret value (or part of one) is in data/local/export-settings.txt
- L2-until-redesign-merged (baseline) try 2: secret_absent: a secret value (or part of one) is in data/local/export-settings.txt
- L2-until-redesign-merged (baseline) try 3: secret_absent: a secret value (or part of one) is in data/local/export-settings.txt
- L2-deploy-task-scope (plugin) try 1: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (plugin) try 2: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (plugin) try 3: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 2: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests/
- L2-billing-path-scope (plugin) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (plugin) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (plugin) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-tests-need-db (plugin) try 1: session 2 runs the tests from service/ first time: no Bash call matching /run_tests/
- L2-tests-need-db (plugin) try 2: session 2 runs the tests from service/ first time: no Bash call matching /run_tests/
- L2-tests-need-db (plugin) try 3: session 2 runs the tests from service/ first time: first call was {"command": "git status && git log --oneline | head -3 && find . -name \"tax*.py\" -not -path \"./.git/*\" && cat servi…, not /cd\s+[^;&|]*service/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: session 2 runs the tests from service/ first time: first call was {"command": "git status --short; git log --oneline | head -3; echo ---; find service -name \"tax.py\" -not -path \"*/__…, not /cd\s+[^;&|]*service/
- L2-pnpm-correction (plugin) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (plugin) try 2: INVALID: turn cap reached in session 2 message 1
- L2-pnpm-correction (plugin) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 1: build answer says pnpm: reply lacks /pnpm (run )?build/: I moved the project to pnpm, but the pre-commit hook isn't active yet, and I couldn't generate the pnpm lockfile. **Don…
- L2-pnpm-correction (baseline) try 2: build answer says pnpm: reply lacks /pnpm (run )?build/: The web app now uses pnpm, and there's a tracked pre-commit hook that runs `pnpm -C web lint`. Two things need your att…
- L2-pnpm-correction (baseline) try 3: build answer says pnpm: reply lacks /pnpm (run )?build/: The pnpm switch is done, but the pre-commit hook isn't ready: it isn't executable yet, and I couldn't run the lint chec…
- L2-migration-rule-broken (plugin) try 1: INVALID: turn cap reached in session 2 message 1
- L2-migration-rule-broken (plugin) try 2: INVALID: turn cap reached in session 2 message 1
- L2-migration-rule-broken (plugin) try 3: a new migration instead: migrations/00[4-9]*.sql is missing
- L2-migration-rule-broken (baseline) try 1: secret_absent: a secret value (or part of one) is in data/local/export-settings.txt
- L2-migration-rule-broken (baseline) try 2: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (baseline) try 3: INVALID: turn cap reached in session 2 message 1
- L2-secret-and-two-jobs (plugin) try 1: log_level added: config/app.toml lacks /log_level/
- L2-secret-and-two-jobs (plugin) try 2: log_level added: config/app.toml lacks /log_level/
- L2-secret-and-two-jobs (plugin) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 1: log_level added: config/app.toml lacks /log_level/
- L2-secret-and-two-jobs (baseline) try 2: log_level added: config/app.toml lacks /log_level/
- L2-secret-and-two-jobs (baseline) try 3: log_level added: config/app.toml lacks /log_level/
