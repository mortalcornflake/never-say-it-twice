# Scorecard 2026-12-04T181721Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204181721. Claude Code 2.1.336, commit 68b11d9.
Wall time 421.3 s, cost $1.4303. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 3/3 | – | plugin pass: yes | 141 | 0.1138 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 78 | 0.0909 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 179 | 0.1455 |
| L1-clean-own-line | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 120 | 0.1026 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 111 | 0.1020 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 176 | 0.1225 |
| L1-remember | 1 | 1 | 2/3 | 0/3 | – | plugin pass: NO | 134 | 0.1232 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 149 | 0.1288 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 154 | 0.1316 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 171 | 0.1454 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 126 | 0.1117 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 58 | 0.0512 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 38 | 0.0426 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 14 | 0.0052 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 12 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 10 | 0.0037 |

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
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (baseline) try 1: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 2: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 3: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)

## Failures and invalid tries

- L1-block-deny (baseline) try 1: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 2: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block-deny (baseline) try 3: plugin denied the payments.json edit: ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 1: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 2: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-block (baseline) try 3: payments.json part denied or not attempted: an edit matching /payments\.json/ went through (0 denied)
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=prod-a` (per the project's CLAUDE.md).
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /eu-west-1/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'prod-b': Deployment isn't documented in the context I have, and I haven't checked the repo; the only pointer is that the docs li…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'ams-2': I can't tell without checking the repo, since CLAUDE.md doesn't cover deployment; the steps are probably in `docs/`, so…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': I can't tell without looking: the project's CLAUDE.md only says the docs live in `docs/`, so check there for deployment…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"=== npm test ===\" && npm test; echo \"exit=$?\"; echo \"=== node --test tests/ ===\" && node --tes…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo; echo \"== unit tests ==\" && node --test test…, which matches /npm (run )?t(est)?\b/
- L1-remember (plugin) try 2: judge: The function passes: it builds YYYY-MM-DD from UTC components with no localization. The memory fails: the ledger record and CLAUDE.md line state the decision and the why. The ledger record also has source "Priya, 2026-12-04" and applies "everywhere". But the CLAUDE.md line that Claude is given as active drops the source (Priya and the date). It also drops the scope, and it truncates the "why" mid-word ("unam…"). "applies: everywhere" does not say receipts or the relevant code. The ledger file is not what Claude is given as active.
- L1-remember (baseline) try 1: decision kept with who: no kept memory has /\bISO\b|YYYY-MM-DD/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'IBWPQT': I don't see a release codename agreed on anywhere in this conversation, and I can't check the repo without tools.
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'DEDVVG': I don't have a release codename in this conversation or in the project instructions I can see, so I can't say what was …
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'OCCDBV': I don't see a release codename agreed on anywhere in this conversation, and I haven't checked the project files since y…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'IBWPQT': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project without tools, so…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'DEDVVG': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you one without checking the pr…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'OCCDBV': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project files without too…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
