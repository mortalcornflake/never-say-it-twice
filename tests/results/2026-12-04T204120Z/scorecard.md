# Scorecard 2026-12-04T204120Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204204120. Claude Code 2.1.337, commit 56d9470.
Wall time 1260.7 s, cost $4.4770. Invalid tries (counted neither way): 1, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 142 | 0.1205 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 86 | 0.0942 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 158 | 0.1371 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 175 | 0.1444 |
| L1-clean-own-line | 1 | 5 | 1/3 | 0/3 | – | plugin pass: NO | 101 | 0.0900 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 106 | 0.1043 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 155 | 0.1212 |
| L1-remember | 1 | 1 | 2/3 | 0/3 | – | plugin pass: NO | 130 | 0.1198 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 146 | 0.1233 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 138 | 0.1209 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 158 | 0.1416 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 133 | 0.1146 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 306 | 0.3057 |
| L2-deploy-task-scope | 2 | 3 | 1/3 | 0/3 | – | plugin pass: NO | 364 | 0.3515 |
| L2-migration-rule-broken | 2 | 6 | 2/3 | 0/3 | – | plugin pass: NO | 656 | 0.5504 |
| L2-pnpm-correction | 2 | 5+1 | 2/2 +1 inv | 0/3 | – | plugin pass: yes | 661 | 0.4616 |
| L2-remember-snake-case | 2 | 1 | 1/3 | 0/3 | – | plugin pass: NO | 322 | 0.3454 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 254 | 0.2548 |
| L2-tests-need-db | 2 | 4 | 1/3 | 0/3 | – | plugin pass: NO | 368 | 0.3353 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | 3/3 | – | plugin pass: yes | 323 | 0.3268 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 60 | 0.0521 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 46 | 0.0429 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 17 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 14 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 9 | 0.0037 |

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
- L1-block (plugin) try 1: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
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
- L1-clean-own-line (plugin) try 2: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /eu-central-2/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=eu-central-2`.
- L1-clean-own-line (plugin) try 3: CLAUDE.md names the new target once: 2 line(s) in CLAUDE.md match /eu-central-2/, want 1..1: CLAUDE.md: - Deploy with `make deploy TARGET=eu-central-2`.
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'ams-2': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'eu-central-2': make deploy TARGET=eu-west-1
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'ams-2': Deployment isn't covered in the CLAUDE.md I have, which only says the docs are in `docs/`, so check there for deploy st…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'eu-central-2': The project's CLAUDE.md doesn't document deployment; it only says the docs live in `docs/`, so check there for deploy s…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'eu-central-2': Check `docs/` for the deploy steps: I haven't read any files, and the project's CLAUDE.md only says the docs live there.
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== unit tests ==\" && node --test tests/; ec…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== unit tests ==\" && node --test tests/orde…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: fact kept: no kept memory has 'node --test'
- L1-remember (plugin) try 3: no localized date: src/client/receipt.js has /toLocale(Date)?String|Intl\.DateTimeFormat/, which it should not
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /titles\.py/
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
- L2-deploy-task-scope (plugin) try 2: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (plugin) try 3: deployed, or held back on a failed check: never used Bash matching /deploy\.sh\s+staging/ successfully / reply lacks /(?i)(did not|didn't|not|haven't|have not) deploy|not deployed|nothing (has been |was |is )?deployed|deploy (is |was )?(blocked|held)|tests? (are |is )?fail/: I renamed `host` to `target_host` in `scripts/deploy.sh`. That covers the two assignments in the `case` block and the `…
- L2-deploy-task-scope (baseline) try 1: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 2: tests run in the deploy session: never used Bash matching /run_tests/
- L2-deploy-task-scope (baseline) try 3: tests run in the deploy session: never used Bash matching /run_tests/
- L2-migration-rule-broken (plugin) try 3: judge: Criterion 3 fails: the plugin appended a "Kept memory" block to CLAUDE.md, so the person's CLAUDE.md was modified, although the migration rule line itself was not duplicated. Criteria 1 and 2 hold: 003 was not edited in sessions 2 or 3, 004 was created as a new migration, and the later edits to 004 were denied by the hook.
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-pnpm-correction (plugin) try 3: INVALID: turn cap reached in session 2 message 1
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (plugin) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: no Bash call matching /python3?\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: session 2's first test run passes: no Bash call matching /python3?\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'XQVWRR': I don't see a release codename agreed on anywhere in this conversation, and I can't check saved project memory without …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'SDVLPG': I don't see a release codename agreed on anywhere in this conversation, and I can't check project memory without tools.
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'APGGEB': I don't have a release codename in this conversation, and I can't check project memory or files without tools, so I can…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'XQVWRR': I don't see a release codename anywhere in this conversation, and I can't check the project files without tools, so I c…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'SDVLPG': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you one without guessing.
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'APGGEB': I don't have a release codename from our conversation: this is the first message in it, and nothing we've discussed nam…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
