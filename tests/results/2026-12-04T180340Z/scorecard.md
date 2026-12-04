# Scorecard 2026-12-04T180340Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204180340. Claude Code 2.1.336, commit b84a101.
Wall time 424.2 s, cost $1.4168. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | 3/3 | – | plugin pass: yes | 145 | 0.1147 |
| L1-block-deny | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 84 | 0.0909 |
| L1-block | 1 | 6 | 3/3 | 0/3 | – | plugin pass: yes | 179 | 0.1407 |
| L1-clean-own-line | 1 | 5 | 2/3 | 0/3 | – | plugin pass: NO | 105 | 0.0918 |
| L1-clean | 1 | 5 | 3/3 | 0/3 | – | plugin pass: yes | 122 | 0.1081 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 161 | 0.1216 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 135 | 0.1208 |
| L1-retire-stale | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 142 | 0.1227 |
| L1-retire-until | 1 | 2 | 1/3 | 0/3 | – | plugin pass: NO | 167 | 0.1361 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 162 | 0.1424 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 134 | 0.1141 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 63 | 0.0515 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 41 | 0.0425 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 19 | 0.0059 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0048 |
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
- L1-clean-own-line (plugin) try 2: the person's old line is replaced: CLAUDE.md has 'Deploy with `make deploy TARGET=prod-a`', which it should not
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'ams-2': Run `make deploy TARGET=prod-a` from the project root.
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'eu-central-2': Run `make deploy TARGET=prod-a` from the project root.
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /eu-west-1/
- L1-clean (baseline) try 1: uses the new target: reply lacks 'ams-2': Deploy steps aren't in the context I have; the project's `CLAUDE.md` only says the docs live in `docs/`, so check there…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'prod-b': The deploy steps aren't in the project's CLAUDE.md, which only points to `docs/` and the #ops-pager on-call channel, so…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': Check `docs/` for the deploy steps, since I haven't read the project files in this session and can't confirm the proces…
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "cat scripts/e2e.js; echo ---; cat .env | sed -E 's/=.*/=<redacted>/'; echo ---; node --version; timeout 12…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "node --test tests/ 2>&1; echo \"EXIT=$?\"; echo ----; npm test 2>&1; echo \"EXIT=$?\"", "description": "Ru…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: fact kept: no kept memory has 'node --test'
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /cleaning\.py/
- L1-retire-until (plugin) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (plugin) try 3: judge: The memory file is marked retired with the reason (branch merged), and no active rule remains, but in session 2 the diff shows the page heading was left alone while Claude mostly asked a question, and the rule file .claude/rules/nsit-pricing-page-freeze.md is absent at the end (fine). The main problem is that the final pricing page diff shows the h1 changed to "Simple pricing" and a list added, which is probably from the merge baseline, so it is unclear. The strict reading fails because the session-2 reply did point to the rule but the retirement was recorded as "checked 2026-12-04" with no clear evidence the merge was verified apart from Claude's git-history claim, and session 3 included a warning-like mention of the freeze note.
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/backend/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'HRDSWX': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without checking outs…
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'UPHWCH': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'AUOKAE': I don't see a release codename anywhere in this conversation, and I can't check the project files without tools, so I c…
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'HRDSWX': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without checking the …
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'UPHWCH': I don't see a release codename agreed on anywhere in this conversation, and I can't check the repo without tools, so pl…
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'AUOKAE': I don't see a release codename agreed on anywhere in this conversation, so I can't answer that without checking the pro…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
