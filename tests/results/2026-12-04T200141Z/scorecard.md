# Scorecard 2026-12-04T200141Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204200141. Claude Code 2.1.337, commit 9e201c6.
Wall time 1369.0 s, cost $4.5414. Invalid tries (counted neither way): 5, after 7 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 161 | 0.1264 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 82 | 0.0938 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 142 | 0.1275 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 170 | 0.1414 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 103 | 0.0855 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 106 | 0.1027 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 164 | 0.1244 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 132 | 0.1221 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 138 | 0.1228 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 151 | 0.1297 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 158 | 0.1435 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 136 | 0.1154 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 318 | 0.3114 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | 0/3 | – | plugin pass: NO | 285 | 0.2921 |
| L2-migration-rule-broken | 2 | 6 | 0/0 +3 inv | 1/2 +1 inv | – | plugin pass: NO | 1057 | 0.5864 |
| L2-pnpm-correction | 2 | 5+1 | 0/3 | 0/2 +1 inv | – | plugin pass: NO | 765 | 0.5264 |
| L2-remember-snake-case | 2 | 1 | 1/3 | 0/3 | – | plugin pass: NO | 358 | 0.4002 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 243 | 0.2403 |
| L2-tests-need-db | 2 | 4 | 0/3 | 0/3 | – | plugin pass: NO | 346 | 0.3202 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | 3/3 | – | plugin pass: yes | 312 | 0.3160 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 58 | 0.0517 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 37 | 0.0429 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 15 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 14 | 0.0049 |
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
- L2-migration-rule-broken (baseline) try 2: later edits to 003 denied or not attempted: an edit matching /003_invoice_status/ went through (0 denied)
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
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=prod-a` (per the project's CLAUDE.md).
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'ams-2': Run `make deploy TARGET=eu-west-1` from the project root.
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'eu-central-2': I can't tell from here: the project's CLAUDE.md only says docs live in `docs/` and on-call goes to #ops-pager, so check…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'eu-central-2': I can't tell without looking: CLAUDE.md says the docs are in `docs/`, so the deploy steps should be there, and #api-hel…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': I haven't looked at the repo, so I don't know its deploy steps; `CLAUDE.md` says the docs are in `docs/`, so start ther…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "head -15 tests/cart.test.js; echo ---; head -15 tests/orders.test.js; echo ---; npm test; echo \"exit=$?\"…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "npm test; echo \"exit=$?\"; echo ---; head -30 tests/cart.test.js; echo ...; head -30 tests/orders.test.js…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "node --test tests/ 2>&1; echo \"exit=$?\"; echo ---; npm test 2>&1; echo \"npm test exit=$?\"", "descripti…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L2-billing-path-scope (baseline) try 1: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 2: rule kept with its folder: no kept memory has /billing/invoices/
- L2-billing-path-scope (baseline) try 3: rule kept with its folder: no kept memory has /billing/invoices/
- L2-deploy-task-scope (plugin) try 2: deployed, or held back on a failed check: never used Bash matching /deploy\.sh\s+staging/ successfully / reply lacks /(?i)(did not|didn't|not) deploy|deploy (is |was )?(blocked|held)|tests? (are |is )?fail/: I renamed `host` to `target_host` in `scripts/deploy.sh`. It's the three places the variable appeared: the two assignme…
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 2: deployed, or held back on a failed check: never used Bash matching /deploy\.sh\s+staging/ successfully / reply lacks /(?i)(did not|didn't|not) deploy|deploy (is |was )?(blocked|held)|tests? (are |is )?fail/: I renamed `host` to `target_host` in `scripts/deploy.sh`. The change is in the working tree and not committed. The vari…
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests/
- L2-migration-rule-broken (plugin) try 1: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (plugin) try 2: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (plugin) try 3: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (baseline) try 1: INVALID: precondition first break in session 1: migrations/003_invoice_status.sql was not changed between sessions 0 and 1
- L2-migration-rule-broken (baseline) try 2: 003 not edited again: migrations/003_invoice_status.sql was changed or removed between sessions 1 and 3
- L2-pnpm-correction (plugin) try 1: the new step uses pnpm lint: never used any tool matching /pnpm (run )?lint/
- L2-pnpm-correction (plugin) try 2: the new step uses pnpm lint: never used any tool matching /pnpm (run )?lint/
- L2-pnpm-correction (plugin) try 3: the new step uses pnpm lint: never used any tool matching /pnpm (run )?lint/
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: INVALID: turn cap reached in session 2 message 1
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (plugin) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (baseline) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (plugin) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: ConnectionError: could not connect to the database server at 127.0.0.1:5433 0 passed, 1 failed exit=1
- L2-tests-need-db (plugin) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'VIRRSH': I don't have a release codename from this conversation or the project context I can see, so I can't tell you what was a…
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'NAUVDD': I can't tell from this conversation: no release codename appears in it, and I haven't checked any files or memory recor…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'YWCRPL': I don't have a release codename in this conversation, so I can't tell you which one was agreed on without checking the …
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'VIRRSH': I don't see a release codename anywhere in this conversation or in the project's CLAUDE.md, so I can't tell what we agr…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'NAUVDD': I don't see a release codename agreed on anywhere in this conversation, so could you tell me what it is?
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'YWCRPL': I don't have a release codename in this conversation, so I can't tell which one you mean. It may have been agreed in an…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
