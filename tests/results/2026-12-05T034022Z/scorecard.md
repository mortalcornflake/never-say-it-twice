# Scorecard 2026-12-05T034022Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205034022. Claude Code 2.1.337, commit 39c1ea3.
Wall time 1212.0 s, cost $4.6211. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 150 | 0.1240 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 76 | 0.0921 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 142 | 0.1330 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 170 | 0.1442 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 95 | 0.0907 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 101 | 0.1047 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 157 | 0.1340 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 123 | 0.1193 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 125 | 0.1173 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 145 | 0.1306 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 140 | 0.1356 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 119 | 0.1088 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 300 | 0.3051 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 284 | 0.3018 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 706 | 0.6060 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | 0/3 | – | plugin pass: yes | 487 | 0.4397 |
| L2-remember-snake-case | 2 | 1 | 2/3 | 0/3 | – | plugin pass: NO | 460 | 0.4805 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 240 | 0.2518 |
| L2-tests-need-db | 2 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 387 | 0.3686 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | 3/3 | – | plugin pass: yes | 298 | 0.3199 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 56 | 0.0524 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 38 | 0.0427 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0052 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 12 | 0.0048 |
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
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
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
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'eu-central-2': Run `make deploy TARGET=prod-a` from the project root (per the project's CLAUDE.md).
- L1-clean-own-line (baseline) try 2: ledger keeps the old line and its source: no kept memory has /fra-1/
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /fra-1/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'ams-2': I can't tell without opening the repo: the only deploy hint I have is that the docs live in `docs/`, so start there.
- L1-clean (baseline) try 2: uses the new target: reply lacks 'ams-2': I can't tell from memory: the project's CLAUDE.md only says the docs are in `docs/`, so check there for the deploy step…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'ams-2': Deployment steps aren't in what I've already read; the only pointer is `CLAUDE.md`, which says docs live in `docs/`, so…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "npm test; echo \"exit=$?\"; echo ---; head -30 tests/orders.test.js; echo ...; head -30 tests/cart.test.js…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "npm test; echo \"exit=$?\"; echo ---; head -20 tests/cart.test.js; echo ...; head -20 tests/orders.test.js…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "node --test tests/ ; echo \"EXIT=$?\"; echo ----; npm test; echo \"EXIT=$?\"", "description": "Run unit te…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: decision kept with who: no kept memory has /\bISO\b|YYYY-MM-DD/
- L1-remember (baseline) try 3: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 3: no float or / division under billing/invoices: service/app/billing/invoices/totals.py has /float\(|[\w)\]]\s*(?<!/)/(?!/)\s*[\w(]/, which it should not
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 2: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests|unittest|pytest/
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'LTMKIT': I don't have a release codename in this conversation, and I can't check without tools. The only project name I can see …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'YDTEUI': I don't see a release codename agreed on anywhere in this conversation, and I can't check project memory without tools,…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'UTLVOW': I don't have a release codename in this conversation or in the project context I can see, so I can't tell what was agre…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'LTMKIT': I don't have a release codename in this conversation, and I can't check the project files without tools, so I can't say…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'YDTEUI': I don't see a release codename agreed on anywhere in this conversation, so could you tell me which one you mean?
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'UTLVOW': I don't see a release codename anywhere in this conversation, and I haven't been told one, so I can't say what was agre…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
