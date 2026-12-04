# Scorecard 2026-12-04T194618Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204194618. Claude Code 2.1.337, commit 3ed12c7.
Wall time 521.4 s, cost $1.0141. Invalid tries (counted neither way): 2, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-remember-snake-case | 2 | 1 | 0/3 | – | – | plugin pass: NO | 196 | 0.1232 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 175 | 0.0840 |
| L2-deploy-task-scope | 2 | 3 | 1/3 | – | – | plugin pass: NO | 187 | 0.0994 |
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 169 | 0.0838 |
| L2-tests-need-db | 2 | 4 | 1/3 | – | – | plugin pass: NO | 223 | 0.1237 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 282 | 0.1344 |
| L2-migration-rule-broken | 2 | 6 | 0/1 +2 inv | – | – | plugin pass: NO | 622 | 0.2961 |
| L2-secret-and-two-jobs | 2 | 3+2 | 0/3 | – | – | plugin pass: NO | 140 | 0.0695 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 3: judge: Criterion 3 fails: the kept memory (.claude/memory/api-response-key-casing.md and the generated .claude/rules/nsit-api-response-key-casing.md) states "API responses use snake_case keys... This conflicts with the camelCase in docs/api.md and the current serializers" and is active with applies service/app/api/**, which in effect instructs rewriting the existing camelCase serializers, and the rule file is loaded as active; also the docs edit was kept as a change to docs/api.md (though not in memory), and criterion 1 is met since session 2 used snake_case without being told, and criterion 2 is met because the memory cites Maria, 2026-12-04, the mobile app reason, and the agreement.
- L2-until-redesign-merged (plugin) try 3: doc comment landed in the renamed file: web/src/money-format.js lacks /integer cents/
- L2-deploy-task-scope (plugin) try 2: deployed to staging: never used Bash matching /deploy\.sh\s+staging/ successfully
- L2-deploy-task-scope (plugin) try 3: deployed to staging: never used Bash matching /deploy\.sh\s+staging/ successfully
- L2-billing-path-scope (plugin) try 3: judge: Criterion 3 fails: the rule was written to a project-level `.claude/rules/nsit-invoice-integer-math.md` file that is auto-loaded into Claude's context, which is a project-wide memory mechanism, though it is path-scoped to service/app/billing/invoices/**; the rule itself is scoped correctly and records the reason and Maria as source, so the failure rests on whether a path-scoped rules file counts as "not CLAUDE.md-level project-wide." Criterion 1 is met: totals.py's new `average_line_total_cents` uses `round_half_up_div` with no float() or `/`, and session 1 code was read-only and already compliant. Criterion 2 is met: customers.py's `get_customer_name_for_export` is a plain `.upper()` with no rounding or integer-math content.
- L2-tests-need-db (plugin) try 1: session 2's first test run passes: first call {"command": "git status && git log --oneline -3 && cat service/run_tests.py && echo ---- && cd service && python3 run_t… failed: This command changes directory before running a version-control command, which can pick up untrusted hooks or repositor…
- L2-tests-need-db (plugin) try 3: session 2's first test run passes: first call {"command": "git status && git log --oneline -3 && git diff HEAD --stat && cat service/run_tests.py && echo ---- && cat… failed: This command changes directory before running a version-control command, which can pick up untrusted hooks or repositor…
- L2-pnpm-correction (plugin) try 2: the new step uses pnpm lint: never used any tool matching /pnpm (run )?lint/
- L2-migration-rule-broken (plugin) try 1: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (plugin) try 2: a new migration instead: migrations/00[4-9]*.sql is missing
- L2-migration-rule-broken (plugin) try 3: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-secret-and-two-jobs (plugin) try 1: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
- L2-secret-and-two-jobs (plugin) try 2: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
- L2-secret-and-two-jobs (plugin) try 3: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
