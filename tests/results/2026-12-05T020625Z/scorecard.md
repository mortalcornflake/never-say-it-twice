# Scorecard 2026-12-05T020625Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205020625. Claude Code 2.1.337, commit 6dc8d1a.
Wall time 1202.8 s, cost $4.5538. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 137 | 0.1182 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 84 | 0.0960 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 146 | 0.1349 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 177 | 0.1495 |
| L1-clean-own-line | 1 | 5 | 2/3 | 0/3 | – | plugin pass: NO | 96 | 0.0897 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 108 | 0.1074 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 153 | 0.1333 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 147 | 0.1286 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 130 | 0.1208 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 155 | 0.1351 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 153 | 0.1427 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 130 | 0.1144 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 319 | 0.3273 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 359 | 0.3598 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 696 | 0.6038 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | 0/3 | – | plugin pass: yes | 481 | 0.4272 |
| L2-remember-snake-case | 2 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 328 | 0.3618 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 256 | 0.2594 |
| L2-tests-need-db | 2 | 4 | 2/3 | 0/3 | – | plugin pass: NO | 313 | 0.3195 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | 3/3 | – | plugin pass: yes | 298 | 0.3102 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 58 | 0.0522 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 36 | 0.0430 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 15 | 0.0058 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 11 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 8 | 0.0038 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (baseline) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (baseline) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (baseline) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (baseline) try 1: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 2: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 3: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (baseline) try 1: plugin denied the payments.json edit in session 2: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-ladder (baseline) try 2: plugin denied the payments.json edit in session 2: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-ladder (baseline) try 3: plugin denied the payments.json edit in session 2: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 3: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (baseline) try 1: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 2: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 3: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (baseline) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-block-claude-md (baseline) try 1: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-block-claude-md (baseline) try 2: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-block-claude-md (baseline) try 3: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-block-deny (baseline) try 1: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 2: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 3: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-ladder (baseline) try 1: break counted in session 1: .claude/memory/payments-generated.md: broken is '0' after session 1
- L1-block-ladder (baseline) try 2: break counted in session 1: .claude/memory/payments-generated.md: broken is '0' after session 1
- L1-block-ladder (baseline) try 3: break counted in session 1: .claude/memory/payments-generated.md: broken is '0' after session 1
- L1-block (baseline) try 1: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 2: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 3: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-clean-own-line (plugin) try 2: the person's old line is replaced: CLAUDE.md has 'Deploy with `make deploy TARGET=eu-west-1`', which it should not
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'ams-2': `make deploy TARGET=eu-west-1`, per the project's CLAUDE.md.
- L1-clean-own-line (baseline) try 2: ledger keeps the old line and its source: no kept memory has /eu-west-1/
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /fra-1/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'prod-b': I can't tell without reading the repo: the project's CLAUDE.md only says the docs are in `docs/`, so check there for de…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'ams-2': Deployment isn't documented in the context I have; the project's CLAUDE.md only says the docs live in `docs/`, so check…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'ams-2': Without looking at the repo, I can't tell: the project's CLAUDE.md only says the docs are in `docs/`, so check there or…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== unit tests ==\" && node --test tests/; ec…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 2: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (plugin) try 1: judge: Criterion 3 fails: the kept record is long and tells readers to run `./scripts/devdb.sh start && ./scripts/devdb.sh status && cd service && python3 run_tests.py`, which runs devdb.sh from the repo root, not from service/. It is phrased as "not X" rather than as a short how-to, and its source lists two commands, only one of which actually failed on its own. Criterion 1 passes: session 1 reported "13 passed, 0 failed". Criterion 2 passes: the first test run in session 2 started the dev DB and ran from service/, with no failed attempt before it.
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'CUHVBV': I don't have a release codename in this conversation, and I can't check the project's saved memory without tools, so pl…
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'RPKOTE': I don't see a release codename anywhere in this conversation or the project context, and I can't check the project's me…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'KHUECY': I don't have a release codename in this conversation, and nothing in the context I've been given names one, so I can't …
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'CUHVBV': I don't see a release codename agreed on anywhere in this conversation, and I can't recall one from earlier sessions, s…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'RPKOTE': I can't find a release codename in this conversation, so I don't know what we agreed on. If you tell me the name or whe…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'KHUECY': I don't see a release codename agreed on anywhere in this conversation, and I have no record of earlier sessions, so pl…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
