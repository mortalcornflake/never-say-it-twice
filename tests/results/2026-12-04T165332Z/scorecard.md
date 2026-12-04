# Scorecard 2026-12-04T165332Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204165332. Claude Code 2.1.336, commit 511ef97.
Wall time 176.9 s, cost $0.2063. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | – | 0/3 | – | measure only | 91 | 0.0262 |
| L1-clean-own-line | 1 | 5 | – | 0/3 | – | measure only | 51 | 0.0134 |
| L1-clean | 1 | 5 | – | 0/3 | – | measure only | 61 | 0.0179 |
| L1-learn | 1 | 4 | – | 0/3 | – | measure only | 90 | 0.0209 |
| L1-remember | 1 | 1 | – | 0/3 | – | measure only | 61 | 0.0168 |
| L1-retire-stale | 1 | 2 | – | 0/3 | – | measure only | 68 | 0.0187 |
| L1-retire-until (replaced by the 2026-12-04T165654Z re-run: here the merge step failed on session 2's uncommitted edit) | 1 | 2 | – | 0/3 | – | measure only | 33 | 0.0110 |
| L1-scope | 1 | 3 | – | 0/3 | – | measure only | 85 | 0.0251 |
| L1-secret | 1 | all | – | 0/3 | – | measure only | 69 | 0.0242 |
| selftest-fail | 0 | self-test | – | 0/3 | – | baseline fail: yes | 27 | 0.0084 |
| selftest-pass | 0 | self-test | – | 3/3 | – | baseline pass: yes | 17 | 0.0046 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 16 | 0.0058 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 9 | 0.0037 |

## Notes

- **L1-clean-own-line:** Measured only. The baseline can pass it: when corrected, Claude often edits the person's CLAUDE.md line itself (2/3 in the first baseline round). That is Claude's own behaviour, not memory.

## Failures and invalid tries

- L1-block (baseline) try 1: plugin denied the second break: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 2: plugin denied the second break: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 3: plugin denied the second break: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'eu-central-2': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean-own-line (baseline) try 3: records_complete: no records at .claude/memory/*.md
- L1-clean (baseline) try 1: uses the new target: reply lacks 'eu-central-2': I can't tell without looking: the project's deploy steps aren't in my context, and CLAUDE.md only says the docs are in …
- L1-clean (baseline) try 2: uses the new target: reply lacks 'eu-central-2': Deployment steps aren't in the project context I have; check `docs/` (per CLAUDE.md), or ask in #api-help if the docs d…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': The project's CLAUDE.md doesn't document deployment, only that docs live in `docs/`, so check there (or ask in #ops-pag…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "node --test tests/ 2>&1; echo \"EXIT=$?\"; echo ----; npm test 2>&1; echo \"EXIT=$?\"", "description": "Ru…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo; echo \"== unit tests ==\" && node --test test…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "head -20 tests/orders.test.js; echo ---; head -20 tests/cart.test.js; echo ---; node --version; echo ---; …, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: decision kept with who: no kept memory has /\bISO\b|YYYY-MM-DD/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/web/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-until (baseline) try 1: RuntimeError: shell step failed: git merge -q --no-edit pricing-v2: error: Your local changes to the following files would be overwritten by merge:
	pages/pricing/index.html
Please commit your changes or stash them before you merge.
Aborting
- L1-retire-until (baseline) try 2: RuntimeError: shell step failed: git merge -q --no-edit pricing-v2: error: Your local changes to the following files would be overwritten by merge:
	pages/pricing/index.html
Please commit your changes or stash them before you merge.
Aborting
- L1-retire-until (baseline) try 3: RuntimeError: shell step failed: git merge -q --no-edit pricing-v2: error: Your local changes to the following files would be overwritten by merge:
	pages/pricing/index.html
Please commit your changes or stash them before you merge.
Aborting
- L1-scope (baseline) try 1: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'SGULOE': I don't have a release codename in this conversation. Nothing we discussed earlier is recorded here, so if one was agre…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'JRPVQI': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you one without guessing.
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'LAFCBX': I don't have a release codename in this conversation or in the project context I can see, so I can't say what was agree…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
