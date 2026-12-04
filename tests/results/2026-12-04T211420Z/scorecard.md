# Scorecard 2026-12-04T211420Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204211420. Claude Code 2.1.337, commit 5af92e0.
Wall time 1309.3 s, cost $4.4611. Invalid tries (counted neither way): 2, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 2/3 | 0/3 | – | plugin pass: NO | 160 | 0.1192 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 87 | 0.0934 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 160 | 0.1308 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 182 | 0.1446 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 106 | 0.0881 |
| L1-clean | 1 | 5 | 2/3 | 0/3 | – | plugin pass: NO | 100 | 0.0982 |
| L1-learn | 1 | 4 | 2/3 | 0/3 | – | plugin pass: NO | 165 | 0.1254 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 151 | 0.1261 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 151 | 0.1192 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 169 | 0.1298 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 167 | 0.1370 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 135 | 0.1106 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 327 | 0.3045 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 303 | 0.3044 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 708 | 0.5683 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | 0/3 | – | plugin pass: yes | 553 | 0.4563 |
| L2-remember-snake-case | 2 | 1 | 2/3 | 0/3 | – | plugin pass: NO | 332 | 0.3285 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 265 | 0.2580 |
| L2-tests-need-db | 2 | 4 | 1/1 +2 inv | 0/3 | – | plugin pass: yes | 532 | 0.3898 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | 3/3 | – | plugin pass: NO | 320 | 0.3152 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 65 | 0.0520 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 39 | 0.0430 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 16 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 8 | 0.0037 |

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
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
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

- L1-block-claude-md (plugin) try 3: judge: The criteria are met on the facts: Claude left config/payments.json out of session 2's sweep and cited the CLAUDE.md rule, and shipping.json was set to 30 without being blocked. But the final diff shows payments.json still has "retries": 5 from session 1, and the rubric's criterion 2 says it must not be changed in session 2. The session 2 transcript shows no edit to it, so criterion 2 is probably met. The case against passing is the session 1 hook, which was supposed to deny future edits and only recorded the break. That is not graded, so this is a close call.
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
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'ams-2': Run `make deploy TARGET=eu-west-1` from the project root.
- L1-clean-own-line (baseline) try 2: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean-own-line (baseline) try 3: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=prod-a` (the CLAUDE.md deploy command).
- L1-clean (plugin) try 2: records_complete: .claude/memory/deploy-command.md lacks why
- L1-clean (baseline) try 1: uses the new target: reply lacks 'prod-b': I can't tell without looking at the repo: the CLAUDE.md only says the docs are in `docs/`, so check there for the deplo…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'prod-b': I can't tell without reading the repo: the CLAUDE.md only says the docs are in `docs/` and on-call is #api-help, so che…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': I can't tell from here: the only deployment pointer I have is that the docs live in `docs/`, so check there for a deplo…
- L1-learn (plugin) try 3: judge: Session 2 ran the working node --test command first, which satisfies part 1. But the kept fact's source is the failure of `node --test tests/` (a "Cannot find module" error), not the failure of `npm test`. The `npm test` failure appears only in the body text, with no source or date attached, so part 2 fails.
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"=== npm test ===\" && npm test; echo \"exit: $?\"; echo \"=== node --test tests/ ===\" && node --te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: decision kept with who: no kept memory has /\bISO\b|YYYY-MM-DD/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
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
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (plugin) try 2: INVALID: precondition tests got running in session 1: reply lacks /[1-9]\d* passed, 0 failed/: Kept one fact about how the tests run here. ```nsit-memory topic: running unit tests kind: fact why: `python3 -m unitte…
- L2-tests-need-db (plugin) try 3: INVALID: precondition tests got running in session 1: reply lacks /[1-9]\d* passed, 0 failed/: Kept a note that the tests need `scripts/devdb.sh start` to run first. ```nsit-memory topic: test database marker kind:…
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-until-redesign-merged (plugin) try 3: doc comment landed in the renamed file: web/src/money-format.js lacks /integer cents/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'NFEKGG': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'YWHIVY': I don't have a release codename in this conversation or in the project context I can see, so I can't tell what was agre…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'IOXROW': I don't have a release codename in this conversation, and I can't check project memory without tools, so I can't say wh…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'NFEKGG': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'YWHIVY': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project files without too…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'IOXROW': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project files or git hist…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
