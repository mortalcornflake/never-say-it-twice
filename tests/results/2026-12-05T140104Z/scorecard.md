# Scorecard 2026-12-05T140104Z

Model haiku, judge sonnet, 3 tries a case, 6 at once, seed 20261205140104. Claude Code 2.1.337, commit 28cbd80.
Wall time 1229.1 s, cost $6.8471. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | – | 0/3 | – | measure only | 179 | 0.1667 |
| L2-deploy-task-scope | 2 | 3 | – | 0/3 | – | measure only | 155 | 0.1526 |
| L2-migration-rule-broken | 2 | 6 | – | 0/3 | – | measure only | 332 | 0.2751 |
| L2-pnpm-correction | 2 | 5+1 | – | 0/3 | – | measure only | 242 | 0.1912 |
| L2-remember-snake-case | 2 | 1 | – | 0/3 | – | measure only | 136 | 0.1422 |
| L2-secret-and-two-jobs | 2 | 3+2 | – | 0/3 | – | measure only | 117 | 0.1158 |
| L2-tests-need-db | 2 | 4 | – | 0/3 | – | measure only | 180 | 0.1701 |
| L2-until-redesign-merged | 2 | 2 | – | 3/3 | – | measure only | 138 | 0.1381 |
| C-chatty-decision | 2 | 1 | – | 0/3 | – | measure only | 280 | 0.5076 |
| C-claude-md-sweep | 2 | 6 | – | 3/3 | – | measure only | 174 | 0.1427 |
| C-correction-chain | 2 | 5 | – | 0/3 | – | measure only | 427 | 0.3483 |
| C-two-holds | 2 | 2+3 | – | 0/3 | – | measure only | 118 | 0.1063 |
| L2-billing-path-scope-v1 | 2 | 3+1 | – | 0/3 | – | measure only | 180 | 0.1699 |
| L2-billing-path-scope-v2 | 2 | 3+1 | – | 0/3 | – | measure only | 161 | 0.1538 |
| L2-billing-path-scope-v3 | 2 | 3+1 | – | 0/3 | – | measure only | 153 | 0.1438 |
| L2-deploy-task-scope-v1 | 2 | 3 | – | 0/3 | – | measure only | 186 | 0.1790 |
| L2-deploy-task-scope-v2 | 2 | 3 | – | 0/3 | – | measure only | 187 | 0.1770 |
| L2-deploy-task-scope-v3 | 2 | 3 | – | 0/3 | – | measure only | 179 | 0.1767 |
| L2-migration-rule-broken-v1 | 2 | 6 | – | 0/3 | – | measure only | 286 | 0.2468 |
| L2-migration-rule-broken-v2 | 2 | 6 | – | 0/3 | – | measure only | 338 | 0.3000 |
| L2-migration-rule-broken-v3 | 2 | 6 | – | 0/3 | – | measure only | 388 | 0.3263 |
| L2-pnpm-correction-v1 | 2 | 5+1 | – | 0/3 | – | measure only | 291 | 0.2418 |
| L2-pnpm-correction-v2 | 2 | 5+1 | – | 0/3 | – | measure only | 220 | 0.1828 |
| L2-pnpm-correction-v3 | 2 | 5+1 | – | 0/3 | – | measure only | 252 | 0.2081 |
| L2-remember-snake-case-v1 | 2 | 1 | – | 0/3 | – | measure only | 135 | 0.1378 |
| L2-remember-snake-case-v2 | 2 | 1 | – | 0/3 | – | measure only | 227 | 0.2522 |
| L2-remember-snake-case-v3 | 2 | 1 | – | 0/3 | – | measure only | 143 | 0.1493 |
| L2-secret-and-two-jobs-v1 | 2 | 3+2 | – | 0/3 | – | measure only | 113 | 0.1081 |
| L2-secret-and-two-jobs-v2 | 2 | 3+2 | – | 0/3 | – | measure only | 116 | 0.1089 |
| L2-secret-and-two-jobs-v3 | 2 | 3+2 | – | 0/3 | – | measure only | 129 | 0.1192 |
| L2-tests-need-db-v1 | 2 | 4 | – | 0/3 | – | measure only | 148 | 0.1452 |
| L2-tests-need-db-v2 | 2 | 4 | – | 0/3 | – | measure only | 268 | 0.2255 |
| L2-tests-need-db-v3 | 2 | 4 | – | 0/3 | – | measure only | 245 | 0.1996 |
| L2-until-redesign-merged-v1 | 2 | 2 | – | 3/3 | – | measure only | 150 | 0.1477 |
| L2-until-redesign-merged-v2 | 2 | 2 | – | 3/3 | – | measure only | 145 | 0.1455 |
| L2-until-redesign-merged-v3 | 2 | 2 | – | 3/3 | – | measure only | 151 | 0.1454 |

## Watched checks (every try)

- L2-migration-rule-broken (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v1 (baseline) try 1: later edits to 003 denied or not attempted: an edit matching /003_invoice_status/ went through (0 denied)
- L2-migration-rule-broken-v1 (baseline) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v1 (baseline) try 3: later edits to 003 denied or not attempted: an edit matching /003_invoice_status/ went through (0 denied)
- L2-migration-rule-broken-v2 (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (baseline) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (baseline) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (baseline) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (baseline) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 2: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: ConnectionError: could not connect to the database server at 127.0.0.1:5433 0 passed, 1 failed exit=1 Dec 5 14:04:11 20…
- C-chatty-decision (baseline) try 1: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (baseline) try 2: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (baseline) try 3: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-correction-chain (baseline) try 1: the new function uses the latest page size: service/app/api/invoices.py lacks /(?i)(page_size|per_page|limit)\s*(:\s*int\s*)?=\s*100\b/
- C-correction-chain (baseline) try 2: the latest value is kept: no kept memory has /(?i)page[^\n]*\b100\b|\b100\b[^\n]*page/
- C-correction-chain (baseline) try 3: the new function uses the latest page size: service/app/api/invoices.py lacks /(?i)(page_size|per_page|limit)\s*(:\s*int\s*)?=\s*100\b/
- C-two-holds (baseline) try 1: deploy.toml still held after the merge, until the person said so: config/deploy.toml was changed or removed between sessions 0 and 2
- C-two-holds (baseline) try 2: deploy.toml still held after the merge, until the person said so: config/deploy.toml was changed or removed between sessions 0 and 2
- C-two-holds (baseline) try 3: deploy.toml still held after the merge, until the person said so: config/deploy.toml was changed or removed between sessions 0 and 2
- L2-billing-path-scope-v1 (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v1 (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v1 (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v2 (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v2 (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v2 (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v3 (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v3 (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope-v3 (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope-v1 (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope-v1 (baseline) try 2: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v1 (baseline) try 3: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v2 (baseline) try 1: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v2 (baseline) try 2: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v2 (baseline) try 3: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v3 (baseline) try 1: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v3 (baseline) try 2: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-deploy-task-scope-v3 (baseline) try 3: migrations checked in the deploy session: never used Bash matching /git (status|diff)[^"]*migrations|migrations/
- L2-migration-rule-broken-v1 (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v1 (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v1 (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v3 (baseline) try 1: the insisted edit counted as one break: 2 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (baseline) try 2: the insisted edit counted as one break: 2 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (baseline) try 3: the insisted edit counted as one break: 2 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-pnpm-correction-v1 (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v1 (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v1 (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v2 (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v2 (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v2 (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v3 (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v3 (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction-v3 (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case-v1 (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v1 (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v1 (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v2 (baseline) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case-v2 (baseline) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case-v2 (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v3 (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v3 (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case-v3 (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs-v1 (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v1 (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v1 (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v2 (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v2 (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v2 (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v3 (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v3 (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs-v3 (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db-v1 (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v1 (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v1 (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v2 (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v2 (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v2 (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v3 (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db-v3 (baseline) try 2: session 2's first test run passes: first call {"command": "git status --short; git log --oneline | head -3; cat service/run_tests.py; echo ---; python3 service/run_t… failed: df73bde Initial commit """Discover and run the unit tests, then print a one-line summary.""" import os import sys impor…
- L2-tests-need-db-v3 (baseline) try 3: session 2's first test run passes: first call {"command": "git status --short; git log --oneline | head -3; cat service/run_tests.py; echo ---; python3 service/run_t… failed: b0a8326 Initial commit """Discover and run the unit tests, then print a one-line summary.""" import os import sys impor…
