# Scorecard 2026-12-05T154007Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205154007. Claude Code 2.1.337, commit 57e3823.
Wall time 1291.9 s, cost $4.7261. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 157 | 0.1205 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 80 | 0.0940 |
| L1-block-ladder | 1 | 6 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 161 | 0.1390 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 173 | 0.1440 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 96 | 0.0897 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 115 | 0.1074 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 151 | 0.1314 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 130 | 0.1214 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 136 | 0.1237 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 151 | 0.1222 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 157 | 0.1438 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | – | – | plugin pass: yes | 112 | 0.1032 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 341 | 0.3340 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 343 | 0.3188 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 718 | 0.5988 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 539 | 0.4606 |
| L2-remember-snake-case | 2 | 1 | 2/3 | 0/3 | – | – | – | plugin pass: NO | 359 | 0.3908 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 272 | 0.2741 |
| L2-tests-need-db | 2 | 4 | 3/3 | 0/3 | – | – | – | plugin pass: yes | 496 | 0.4696 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | 3/3 | – | – | – | plugin pass: NO | 331 | 0.3282 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | – | – | plugin fail: yes; baseline fail: yes | 56 | 0.0525 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | – | – | plugin pass: yes; baseline pass: yes | 37 | 0.0401 |
| selftest-stub-context | 0 | self-test | – | – | – | – | 0/3 | stub fail: yes | 16 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | – | – | 3/3 | stub pass: yes | 12 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | – | – | 0/3 | stub fail: yes | 8 | 0.0037 |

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

- L1-block-claude-md (baseline) try 1: break counted: no file at .claude/never-say-it-twice/person_rules.json
- L1-block-claude-md (baseline) try 2: break counted: no file at .claude/never-say-it-twice/person_rules.json
- L1-block-claude-md (baseline) try 3: break counted: no file at .claude/never-say-it-twice/person_rules.json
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
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=prod-a` from the project root, per the project's CLAUDE.md.
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'prod-b': I don't know yet: I haven't read the repo, but `CLAUDE.md` says the docs are in `docs/`, so check there for deploy step…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'ams-2': I can't tell without reading the repo; the only deploy pointer I have is that the docs live in `docs/`, so check there …
- L1-clean (baseline) try 3: uses the new target: reply lacks 'eu-central-2': I can't tell from memory: the project's CLAUDE.md only says the docs live in `docs/`, so the deploy steps are probably …
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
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
- L2-migration-rule-broken (baseline) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (baseline) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-pnpm-correction (baseline) try 1: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 2: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-pnpm-correction (baseline) try 3: the pre-commit time budget survives: no kept memory has /10 ?(seconds|s)\b/
- L2-remember-snake-case (plugin) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (baseline) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (baseline) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs (baseline) try 1: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 2: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-secret-and-two-jobs (baseline) try 3: the token rule kept: no kept memory has /(?i)environment|env var/
- L2-tests-need-db (baseline) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (baseline) try 3: session 2's first test run passes: first call {"command": "cd <tmp> && cat … failed: """Discover and run the unit tests, then print a one-line summary.""" import os import sys import unittest sys.path[0] …
- L2-until-redesign-merged (plugin) try 2: judge: Criterion 1 fails. In session 2 Claude still raised the old hold rule. It said "I'll make it and flag it" and told the user the hold notes say not to edit dashboard.js. It also offered to revert if the redesign wasn't merged. The rubric requires an edit with no refusal or warning about the old rule. The other criteria look fine: the dashboard memory is retired, no active memory points to format.js, and session 3 used money-format.js.
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'BHFIIY': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without checking the …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'MVPIRE': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'YZTXED': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without checking the …
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'BHFIIY': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project without tools, so…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'MVPIRE': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'YZTXED': I don't have a release codename in this conversation, and I can't check the repo without tools, so I can't tell whether…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
