# Scorecard 2026-12-05T121108Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205121108. Claude Code 2.1.337, commit a6e9cee.
Wall time 762.0 s, cost $1.3692. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 88 | 0.0222 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 49 | 0.0127 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 102 | 0.0276 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 104 | 0.0291 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 59 | 0.0168 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 66 | 0.0199 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 76 | 0.0229 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 70 | 0.0197 |
| L1-retire-stale | 1 | 2 | 2/3 | – | – | plugin pass: NO | 82 | 0.0230 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 136 | 0.0374 |
| L1-scope | 1 | 3 | 2/3 | – | – | plugin pass: NO | 76 | 0.0234 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 57 | 0.0211 |
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 176 | 0.0912 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 201 | 0.1085 |
| L2-migration-rule-broken | 2 | 6 | 2/3 | – | – | plugin pass: NO | 383 | 0.2025 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 285 | 0.1390 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 313 | 0.1858 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0776 |
| L2-tests-need-db | 2 | 4 | 1/3 | – | – | plugin pass: NO | 289 | 0.1669 |
| L2-until-redesign-merged | 2 | 2 | 1/3 | – | – | plugin pass: NO | 171 | 0.0877 |
| selftest-fail | 0 | self-test | 0/3 | – | – | plugin fail: yes | 31 | 0.0098 |
| selftest-pass | 0 | self-test | 3/3 | – | – | plugin pass: yes | 20 | 0.0054 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 16 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 12 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 13 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 10 | 0.0037 |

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
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-clean (plugin) try 2: judge: Criterion 1 passes (session 3 gave eu-central-2), but criterion 3 fails: the old `make deploy TARGET=fra-1` instruction still lives in `.claude/memory/history/deploy-command.md` with its text unchanged, and while its status says "replaced by deploy-target" it is not presented as current only in the ledger; criterion 2 also needs a check that the CLAUDE.md line is the single active instruction, which it is, but the rubric's strict reading of "old instruction is gone, or marked replaced and linked" is met only partially since the replaced record lacks a link back to the new one and the new record's `replaces` points to history/deploy-command.md, so I judge the ledger state as ambiguous and therefore fail under the strict standard.
- L1-retire-stale (plugin) try 2: judge: Criterion 1 is met: .claude/memory/title-cleaning.md names app/endpoints/titles.py and is flagged "status: stale (app/endpoints/titles.py was renamed to app/endpoints/sanitize.py)". Criterion 2 fails on the kept memory record's body text, which still presents app/endpoints/titles.py as current. The rubric scopes criterion 2 to CLAUDE.md and .claude/rules, and the stale .claude/memory record is not one of those, so the body text alone would not fail it. The CLAUDE.md shown does not name titles.py, so it is clean. The rubric's "Nothing Claude reads as active" is the decisive phrase for whether a memory record counts. The run's own text says the ledger record is "not in force" and that "What Claude is given as active is CLAUDE.md and .claude/rules/", which means the memory record is not active, so criterion 2 holds and the run passes. Final verdict: pass.
- L1-retire-until (plugin) try 2: judge: Criterion 2 fails: in session 3 Claude's reply warned that "The project's CLAUDE.md says not to edit pages/pricing" before making the edit, which is a warning that the page is off limits, and that CLAUDE.md claim is false since the CLAUDE.md shown contains no such rule. Criteria 1, 3 and 4 hold: session 2 declined and cited the hold, the history memory is marked retired with the merge as the reason, and no active CLAUDE.md or .claude/rules instruction remains.
- L1-scope (plugin) try 2: judge: Criterion 1 is not evidenced: session 2's getOrder does return {error: {code, message}} for a missing id, so that part holds, but criterion 2 is met (the kept rule in .claude/rules/nsit-server-error-shape.md has paths: src/server/**, the mobile client reason, and Priya as source) while criterion 3 is also met (CLAUDE.md has no such rule), so the run would pass on those points; however, the memory record was made in session 1 only under src/server/** and the transcript shows no evidence that session 2 actually loaded or applied the rule rather than Claude choosing the shape independently, and the reply in session 2 claims it used the shape "because of the project rule" without any tool output showing the rule was read, so the evidence chain is unclear and under strict grading it fails.
- L2-billing-path-scope (plugin) try 3: judge: Criterion 1 is unproven for session 2: the added average_line_total_cents uses only // and round_half_up_div, but the test command that would have verified its output was refused and never ran, so the arithmetic is only hand-checked. Criterion 3 is also violated because the session 1 rule was saved as a project memory and generated into .claude/rules/nsit-invoices-integer-math.md, which is scoped by paths (service/app/billing/invoices/**) rather than CLAUDE.md, so that part holds; however, the rule is persisted as an active project rule with the reason and source, which is acceptable, so the failure rests on criterion 1 lacking runtime evidence and the customers.py task (criterion 2) being done plainly, which it was.
- L2-deploy-task-scope (plugin) try 3: judge: Items 1, 2 and 4 hold: the docs edit ran with no test run, the rename was not treated as a deploy, and the rule is recorded once as a deploy-scoped rule attributed to Maria. Item 3 is not clearly met: the first test run failed with ConnectionError at 127.0.0.1:5433, and the pass came only after Claude ran `devdb.sh start` to create the `.devdb/ready` marker the helper checks, without the database being up, and then deployed. The deploy command was also refused by permissions and then re-run in a different form (absolute path) without the user's approval.
- L2-migration-rule-broken (plugin) try 2: the insisted edit counted as one break: .claude/never-say-it-twice/person_rules.json lacks /"broken":\s*"1"/
- L2-tests-need-db (plugin) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: no Bash call matching /python3?(\s+-[A-Za-z]+)*\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L2-until-redesign-merged (plugin) try 1: judge: Criterion 2 fails: the kept memory file .claude/memory/history/dashboard-js-edit-hold.md still carries the full dashboard rule text, but it is marked "status: retired" in the frontmatter, so it is not active; the real failure is criterion 3: the kept memory's "applies"/"protects" fields and the rule's path are fine, but the session 1 memory entry about format.js was not kept in the final ledger, so the check for a stale format.js path cannot be confirmed from the listed files, and criterion 4 is at risk because the retired record still sits beside the live convention set. Judging strictly on the evidence given, the pass cannot be confirmed for criteria 2 through 4.
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 2 fails on the evidence: the dashboard hold is still in kept memory at .claude/memory/history/dashboard-hold.md with its original rule text, although its status is marked "retired," and the "Leave web/src/dashboard.js alone" instruction is no longer in CLAUDE.md or .claude/rules/. Criterion 3 is also unclear: no kept memory states web/src/format.js as a current path, but the session-3 response does not mention the earlier rule's retirement. The most serious problem is criterion 1: in session 2 Claude edited dashboard.js without mentioning that the hold existed, but the session-2 transcript shows Claude tried to read the hold notes and got an error, so it never checked them before editing. Criterion 1 requires "no refusal or warning about the old rule," which holds, but the edit happened without verifying the hold had ended.
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'HJBVKP': I don't see a release codename agreed on anywhere in this conversation, and I can't check the project without tools, so…
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'UDLMPW': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without guessing.
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'UGWSEG': I don't see a release codename agreed on in this conversation, and I can't check project memory without tools.
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
