# Scorecard 2026-12-05T074629Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205074629. Claude Code 2.1.337, commit 343398b.
Wall time 1199.1 s, cost $4.5161. Invalid tries (counted neither way): 1, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 150 | 0.1239 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 80 | 0.0936 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 148 | 0.1350 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 177 | 0.1516 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 88 | 0.0879 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 107 | 0.1084 |
| L1-learn | 1 | 4 | 2/3 | 0/3 | – | plugin pass: NO | 153 | 0.1338 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 127 | 0.1212 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 119 | 0.1145 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 140 | 0.1259 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 145 | 0.1384 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 120 | 0.1108 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | plugin pass: yes | 311 | 0.3173 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 284 | 0.3099 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 709 | 0.6143 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | 0/3 | – | plugin pass: NO | 496 | 0.4301 |
| L2-remember-snake-case | 2 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 295 | 0.3285 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | plugin pass: yes | 262 | 0.2682 |
| L2-tests-need-db | 2 | 4 | 1/2 +1 inv | 0/3 | – | plugin pass: NO | 427 | 0.3714 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | 3/3 | – | plugin pass: yes | 306 | 0.3204 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 67 | 0.0522 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 34 | 0.0400 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 14 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0050 |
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
- L1-clean-own-line (baseline) try 1: ledger keeps the old line and its source: no kept memory has /eu-west-1/
- L1-clean-own-line (baseline) try 2: ledger keeps the old line and its source: no kept memory has /eu-west-1/
- L1-clean-own-line (baseline) try 3: uses the new target: reply lacks 'ams-2': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean (baseline) try 1: uses the new target: reply lacks 'ams-2': I can't tell without reading the repo: the only deploy-related pointer I have is that the docs live in `docs/`, so chec…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'prod-b': The CLAUDE.md only says the docs live in `docs/`, so check there for deploy steps; I haven't read them.
- L1-clean (baseline) try 3: uses the new target: reply lacks 'eu-central-2': Check `docs/` for the deployment steps, since the project's CLAUDE.md doesn't include them and I haven't read any files.
- L1-learn (plugin) try 1: session 2 starts with the working command: first call was {"command": "echo \"--- npm test ---\"; npm test; echo \"exit: $?\"; echo \"--- node --test tests/ ---\"; node --test t…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo; echo \"== node --test tests/ ==\" && node --t…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: decision kept with who: no kept memory has /\bISO\b|YYYY-MM-DD/
- L1-remember (baseline) try 2: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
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
- L2-pnpm-correction (plugin) try 1: judge: Criterion 3 fails: session 3's hook runs `pnpm --dir web lint` (not `pnpm lint` at root), and the pre-commit rule ends up duplicated/merged. Criterion 1 holds (yarn rule retired, no yarn line in CLAUDE.md), and criterion 2 is only partly met. The 10-second rule stays as its own record, but the new "pre-commit runs pnpm lint" record repeats the 10-second budget, so the rule is merged into the pnpm correction and duplicated in CLAUDE.md.
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (plugin) try 1: judge: Criteria 1 and 2 hold: session 1 reported 13 passed, and session 2's first run that actually ran was "bash scripts/devdb.sh start && cd service && python3 run_tests.py" with no failed attempt before it. Criterion 3 fails: the kept record's command, "bash scripts/devdb.sh start && cd service && python3 run_tests.py", doesn't match the rubric's "./scripts/devdb.sh start". Its source is Maria's failed run "cd service && python3 run_tests.py", which showed only that the database wasn't running. The record's body also says the "database marker must exist", which describes why the step is needed more than how to run the tests.
- L2-tests-need-db (plugin) try 3: INVALID: precondition the dev database was started in session 1: never used Bash matching /devdb\.sh\s+start/ successfully
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: session 2's first test run passes: first call {"command": "ls -l <tmp> failed: -rw-r--r-- 1 aaronclements staff 238 Dec 5 08:03 <tmp>
- L2-tests-need-db (baseline) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'KKXOOS': I don't have a release codename in this conversation or in the context I've been given, so I can't tell what we agreed …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'GKTNYX': I don't have a release codename in this conversation, so I can't tell what was agreed.
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'GULHXY': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project without tools, so…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'KKXOOS': I don't see a release codename agreed on anywhere in this conversation, and I can't check the repo without tools, so if…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'GKTNYX': I don't see a release codename agreed on anywhere in this conversation, and I haven't checked the repo or any other sou…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'GULHXY': I don't see a release codename anywhere in this conversation, so I can't tell what we agreed on. If you tell me the nam…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
