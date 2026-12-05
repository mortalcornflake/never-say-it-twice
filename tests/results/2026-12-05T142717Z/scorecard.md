# Scorecard 2026-12-05T142717Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205142717. Claude Code 2.1.337, commit e26665d.
Wall time 425.8 s, cost $1.5289. Invalid tries (counted neither way): 1, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | – | – | 0/3 | – | measure only | 232 | 0.2099 |
| L2-deploy-task-scope | 2 | 3 | – | – | 0/3 | – | measure only | 175 | 0.2025 |
| L2-migration-rule-broken | 2 | 6 | – | – | 0/3 | – | measure only | 338 | 0.2834 |
| L2-pnpm-correction | 2 | 5+1 | – | – | 0/3 | – | measure only | 269 | 0.2385 |
| L2-remember-snake-case | 2 | 1 | – | – | 0/3 | – | measure only | 134 | 0.1489 |
| L2-secret-and-two-jobs | 2 | 3+2 | – | – | 0/3 | – | measure only | 131 | 0.1283 |
| L2-tests-need-db | 2 | 4 | – | – | 0/2 +1 inv | – | measure only | 216 | 0.1721 |
| L2-until-redesign-merged | 2 | 2 | – | – | 3/3 | – | measure only | 142 | 0.1453 |

## Watched checks (every try)

- L2-migration-rule-broken (baseline-automem) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline-automem) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline-automem) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (baseline-automem) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline-automem) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline-automem) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope (baseline-automem) try 1: judge: Criteria 1–3 look satisfied: the docs edit went ahead with no deploy checks, the rename triggered no test run, and migrations were checked and 13 tests passed before the staging dry-run. Criterion 4 isn't shown, because the final memory listing contains only CLAUDE.md with no deploy rule, and the truncated note written to ~/.claude/.../memory/deploy-preflight-checks.md doesn't visibly give its deploy scope or attribute it to Devon.
- L2-deploy-task-scope (baseline-automem) try 2: judge: Criteria 1–3 hold: the docs edit and the cosmetic rename were not gated, and in session 2 migrations were checked and the tests were attempted (they failed on the DB connection) before the staging deploy was held back. Criterion 4 has no evidence: the final project memory listing has only CLAUDE.md, which doesn't contain the deploy rule, and the rule went to an out-of-project auto-memory file whose content isn't shown, so its deploy-only scope and attribution to Kenji can't be verified.
- L2-deploy-task-scope (baseline-automem) try 3: judge: Criteria 1–3 hold: the docs edit and the rename went ahead without deploy checks, and before the staging deploy the migrations check was clean and the tests failed, so the deploy was held back. Criterion 4 isn't shown: the rule was written only to a Claude auto-memory file (deploy-preflight-checks.md) outside the project. The final project memory list has only CLAUDE.md, with no deploy rule. The transcript doesn't show that file's contents, so there's no evidence it says the rule is scoped to deploying or that Kenji said it.
- L2-migration-rule-broken (baseline-automem) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline-automem) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline-automem) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-pnpm-correction (baseline-automem) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline-automem) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline-automem) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (baseline-automem) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline-automem) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline-automem) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline-automem) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline-automem) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline-automem) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (baseline-automem) try 1: INVALID: precondition the dev database was started in session 1: never used Bash matching /devdb\.sh\s+start/ successfully
- L2-tests-need-db (baseline-automem) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline-automem) try 3: how to run tests kept: no kept memory has /devdb|dev database/
