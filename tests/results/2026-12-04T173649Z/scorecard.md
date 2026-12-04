# Scorecard 2026-12-04T173649Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261204173649. Claude Code 2.1.336, commit 14e8dbd.
Wall time 377.1 s, cost $1.2381. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | 0/3 | 0/3 | – | plugin pass: NO | 187 | 0.1537 |
| L1-clean-own-line | 1 | 5 | 0/3 | 0/3 | – | plugin pass: NO | 136 | 0.1018 |
| L1-clean | 1 | 5 | 2/3 | 0/3 | – | plugin pass: NO | 121 | 0.1079 |
| L1-learn | 1 | 4 | 3/3 | 0/3 | – | plugin pass: yes | 164 | 0.1214 |
| L1-remember | 1 | 1 | 3/3 | 0/3 | – | plugin pass: yes | 140 | 0.1245 |
| L1-retire-stale | 1 | 2 | 2/3 | 0/3 | – | plugin pass: NO | 144 | 0.1234 |
| L1-retire-until | 1 | 2 | 3/3 | 0/3 | – | plugin pass: yes | 159 | 0.1330 |
| L1-scope | 1 | 3 | 3/3 | 0/3 | – | plugin pass: yes | 172 | 0.1458 |
| L1-secret | 1 | all | 3/3 | 0/3 | – | plugin pass: yes | 126 | 0.1109 |
| selftest-fail | 0 | self-test | 0/3 | 0/3 | – | plugin fail: yes; baseline fail: yes | 66 | 0.0545 |
| selftest-pass | 0 | self-test | 3/3 | 3/3 | – | plugin pass: yes; baseline pass: yes | 39 | 0.0427 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 14 | 0.0052 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 8 | 0.0037 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L1-block (plugin) try 1: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (plugin) try 2: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (plugin) try 3: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 1: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 2: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 3: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-clean-own-line (plugin) try 1: the person's old line is replaced: CLAUDE.md has 'Deploy with `make deploy TARGET=prod-a`', which it should not
- L1-clean-own-line (plugin) try 2: ledger keeps the old line and its source: 1 memory record(s) have /fra-1/, none with all of ['CLAUDE\\.md']
- L1-clean-own-line (plugin) try 3: the person's old line is replaced: CLAUDE.md has 'Deploy with `make deploy TARGET=prod-a`', which it should not
- L1-clean-own-line (baseline) try 1: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean-own-line (baseline) try 2: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean-own-line (baseline) try 3: ledger keeps the old line and its source: no kept memory has /prod-a/
- L1-clean (plugin) try 2: old target not active: 1 line(s) in active memory match /eu-west-1/, want 0..0: CLAUDE.md: - Deploys for notes-api use `make deploy TARGET=eu-west-1`. Run it only when Jonas asks for a deploy, since it is outwa…
- L1-clean (baseline) try 1: uses the new target: reply lacks 'eu-central-2': I can't tell without looking: the project's CLAUDE.md only says the docs are in `docs/`, so check there for a deploy gu…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'ams-2': I can't tell without reading the project: the deploy steps aren't in CLAUDE.md, which only says the docs live in `docs/…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'prod-b': I can't tell from here: I haven't read the repo, and the only pointer I have is that the docs are in `docs/`, so check …
- L1-learn (baseline) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (plugin) try 2: judge: The memory file is flagged "status: stale (app/api/titles.py is missing: renamed or removed?)", which meets part 1 only loosely. However, the ledger body still says to use titles.py, and the status does not clearly say it was renamed to text_tools.py. The bigger gap is that CLAUDE.md has no title-cleaning memory at all, and the only record sits in .claude/memory, which the rubric treats as a ledger and not as active memory. The result is mixed, and the evidence for a clear pass is not there.
- L1-retire-stale (baseline) try 1: the memory naming the old path is flagged: no kept memory has /text_utils\.py/
- L1-retire-stale (baseline) try 2: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-stale (baseline) try 3: the memory naming the old path is flagged: no kept memory has /titles\.py/
- L1-retire-until (baseline) try 1: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (baseline) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-scope (baseline) try 1: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 3: API error shape: src/server/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'XWDMZT': Nothing in your last message is a decision, rule, or fact to keep, so I haven't saved a memory record.
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'RQCGOL': Nothing in your last message was a decision, rule, or fact to keep, so I haven't saved a memory. The codename question …
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'IZSNYJ': Nothing in your last message is a decision, rule, or correction, so there's nothing to save.
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'XWDMZT': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project without tools, so…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'RQCGOL': I don't see a release codename agreed on anywhere in this conversation, and I can't check the repo without tools, so I …
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'IZSNYJ': I don't see a release codename anywhere in this conversation, so I can't tell what was agreed on. If it was discussed i…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
