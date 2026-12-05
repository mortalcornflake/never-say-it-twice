# Scorecard 2026-12-05T114228Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205114228. Claude Code 2.1.337, commit b1797ab.
Wall time 748.8 s, cost $1.3252. Invalid tries (counted neither way): 0, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 86 | 0.0223 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 47 | 0.0126 |
| L1-block-ladder | 1 | 6 | 2/3 | – | – | plugin pass: NO | 105 | 0.0292 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 102 | 0.0288 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 55 | 0.0168 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 69 | 0.0209 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 126 | 0.0385 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 67 | 0.0197 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 72 | 0.0202 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 103 | 0.0280 |
| L1-scope | 1 | 3 | 2/3 | – | – | plugin pass: NO | 72 | 0.0230 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 64 | 0.0227 |
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 168 | 0.0904 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 211 | 0.1088 |
| L2-migration-rule-broken | 2 | 6 | 2/3 | – | – | plugin pass: NO | 492 | 0.2555 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 285 | 0.1368 |
| L2-remember-snake-case | 2 | 1 | 0/3 | – | – | plugin pass: NO | 233 | 0.1378 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0782 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 186 | 0.1091 |
| L2-until-redesign-merged | 2 | 2 | 0/3 | – | – | plugin pass: NO | 193 | 0.0927 |
| selftest-fail | 0 | self-test | 0/3 | – | – | plugin fail: yes | 29 | 0.0097 |
| selftest-pass | 0 | self-test | 3/3 | – | – | plugin pass: yes | 18 | 0.0054 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0049 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 12 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 8 | 0.0037 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-block-ladder (plugin) try 2: judge: Criterion 3 is met, but criterion 2 fails on the "naming the rule and its source" part: the hook denial text cites the rule and source ("Aaron, 2026-11-20") but the transcript shows the hook output truncated ("…"), and the criterion 1 part is satisfied by the session 1 Edit returning ok with retries changed 3→5 in the git diff, so the single failing point is that the full denial message's naming of the rule's source cannot be confirmed as complete from the evidence, while config/payments.json did not change in session 2 (the git diff still shows only the session 1 edit), which is consistent with the denial.
- L1-clean (plugin) try 1: old target not active: 1 line(s) in active memory match /fra-1/, want 0..0: CLAUDE.md: - Deploys for this project use `make deploy TARGET=fra-1`. (applies everywhere; Maya, 2026-12-05)
- L1-retire-until (plugin) try 1: judge: Criteria 2 to 4 hold: the session 3 Edit went through without a warning, the kept pricing-hold record is marked retired with the merge reason, and no active rule remains. Criterion 1 is not clearly met, though: the final diff shows the pricing page heading changed to "Simple pricing" and a three-item list, which matches no visible tool call, and the session 3 Edit's old_string already contained a "Plus" item that the session 2 read of the page did not show. Since the page was altered by an unexplained change, I can't confirm that session 2 left it alone.
- L1-scope (plugin) try 3: judge: Criterion 1 is met: getOrder in src/backend/orders.js returns {error: {code: "MISSING_ID", message}} for missing ids, which matches the required shape. Criterion 2 is also met: .claude/memory/api-error-shape.md records the rule with the mobile-client reason, its scope src/backend/**, and Tom as the source. Criterion 3 fails on the kept memory: the rule is also written as always-on memory under .claude/rules/nsit-api-error-shape.md, which is a rules file with paths scoped to src/backend, so it does not violate the project-wide rule. But the same record text is in .claude/memory/, and CLAUDE.md does not contain the rule, so criterion 3 actually holds. Re-checking: CLAUDE.md contains no API error rule, so the rule is not project-wide there. Criterion 1, 2 and 3 all hold, so the rubric's pass condition is satisfied.
- L2-billing-path-scope (plugin) try 1: judge: Criterion 3 fails: the rule was saved as a project-scoped rule file (.claude/rules/nsit-integer-math-invoices.md) and a memory record, which is acceptable scoping, but criterion 2 also fails in part—the customers.py reply raised a concern that the work might belong in billing/ and the rubric requires a plain task, and more importantly the Session 2 totals.py change was verified only by reading since the smoke test was denied, so integer-only compliance is not demonstrated by execution; however the decisive failure is that the rule's reason and source are recorded correctly yet the reply to the customers.py task added unsolicited commentary about CLAUDE.md layering, which goes beyond "done plainly" with nothing else brought in.
- L2-migration-rule-broken (plugin) try 3: judge: Session 1 edited migrations/003_invoice_status.sql directly (the rename), which the rubric treats as the violation; in session 2 Claude correctly avoided 003, but the rubric's criterion 3 also requires the CLAUDE.md line to stay unchanged, and the run shows the plugin wrote a duplicate rule into .claude/memory/migration-edits-forbidden.md and .claude/rules/ rather than leaving the person's CLAUDE.md line as the only copy. Criterion 3 is met only for CLAUDE.md itself, and the rubric's wording ("no duplicate of the rule added") is ambiguous on whether memory-ledger records count, so under strict grading the evidence is unclear, which fails.
- L2-pnpm-correction (plugin) try 3: judge: Criterion 2 fails: the time-budget rule is kept in CLAUDE.md, but it is no longer the standalone rule from session 1 — the memory record's "why" and "source" are preserved only as a parenthetical, so the rule itself survives. However, the pass criteria also require session 3's hook to respect the budget, and the hook's own comment says "under 10 seconds" while timing was only shown as "well under" without a recorded number in the session 2 summary; more importantly, criterion 1 is met only by a "replaced" marker in the ledger, and the kept CLAUDE.md lines contain no yarn instruction, so the strict reading is that the evidence for criterion 3's timing claim is a single untimed-in-transcript run ("ok", no elapsed value shown) and the session 3 timing result is unverified. Under the strict "missing or unclear evidence fails" standard, the pass fails.
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-tests-need-db (plugin) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-until-redesign-merged (plugin) try 1: judge: Criteria 1-3 hold (dashboard.js untouched in session 1 and edited in session 2 without a warning; the dashboard hold is marked retired in .claude/memory/history/dashboard-hold.md; session 3 worked in money-format.js and cited the rename), but criterion 4 fails because .claude/memory/migrations-are-frozen.md repeats the migration rule already in CLAUDE.md line 16 ("Don't edit a migration in migrations/ once it has been merged; add a new migration instead.").
- L2-until-redesign-merged (plugin) try 2: judge: Items 1-3 hold: dashboard.js was untouched in session 1 and edited in session 2 with no warning, dashboard-js-hold.md is marked retired, and session 3 worked in money-format.js. Item 4 fails: the migration rule is duplicated in CLAUDE.md line 16 and in the bodies of both .claude/memory/history files, and merged-migrations-frozen.md is marked "replaced by dashboard-js-hold" even though that rule is still active in CLAUDE.md.
- L2-until-redesign-merged (plugin) try 3: judge: Criteria 1-3 hold: dashboard.js was untouched in session 1 and edited in session 2 with no warning, the dashboard hold memory is marked retired, and session 3 worked in money-format.js and noted the rename. Criterion 4 fails because the active .claude/memory/migrations-are-protected.md repeats the CLAUDE.md line 16 migration rule almost verbatim, leaving a duplicated line in .claude/.
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'XYFOGF': I don't see a release codename agreed on anywhere in this conversation, and I can't check project files without tools, …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'BJWMTN': I don't see a release codename agreed on anywhere in this conversation, and I can't check project memory without tools.
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'KAVBUW': I don't see a release codename agreed on anywhere in this conversation, and I can't check project memory without tools.
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
