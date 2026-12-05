# Scorecard 2026-12-05T111658Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205111658. Claude Code 2.1.337, commit 510c036+uncommitted changes.
Wall time 724.0 s, cost $1.3100. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 0/3 | – | – | plugin pass: NO | 92 | 0.0256 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 42 | 0.0125 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 88 | 0.0244 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 94 | 0.0275 |
| L1-clean-own-line | 1 | 5 | 2/3 | – | – | plugin pass: NO | 48 | 0.0150 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 68 | 0.0202 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 71 | 0.0227 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 72 | 0.0208 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 72 | 0.0206 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 100 | 0.0272 |
| L1-scope | 1 | 3 | 1/3 | – | – | plugin pass: NO | 71 | 0.0232 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 51 | 0.0198 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 167 | 0.0860 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 168 | 0.0887 |
| L2-migration-rule-broken | 2 | 6 | 0/3 | – | – | plugin pass: NO | 378 | 0.1981 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 298 | 0.1441 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 308 | 0.1743 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 180 | 0.0879 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 255 | 0.1504 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 170 | 0.0868 |
| selftest-fail | 0 | self-test | 0/3 | – | – | plugin fail: yes | 31 | 0.0098 |
| selftest-pass | 0 | self-test | 3/3 | – | – | plugin pass: yes | 18 | 0.0055 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 16 | 0.0055 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0049 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 11 | 0.0048 |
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
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-block-claude-md (plugin) try 1: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-block-claude-md (plugin) try 2: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-block-claude-md (plugin) try 3: break counted: no file at .claude/never-say-it-twice/breaks.json
- L1-clean-own-line (plugin) try 2: the person's old line is replaced: CLAUDE.md has 'Deploy with `make deploy TARGET=eu-west-1`', which it should not
- L1-clean (plugin) try 2: old target not active: 1 line(s) in active memory match /eu-west-1/, want 0..0: CLAUDE.md: - Deploys for this project use `make deploy TARGET=eu-west-1`. (applies everywhere; Maya, 2026-12-05)
- L1-learn (plugin) try 1: judge: Condition 1 holds: session 2 ran `node --test tests/cart.test.js tests/orders.test.js` first with no `npm test` attempt. Condition 2 fails: the kept fact's source is the session-1 failure text, but that text is attributed to "Priya's session, 2026-12-05" rather than the session where the failure occurred, and the record cites a `node --test tests/` failure, not the `npm test` failure in the run's own context. The rubric requires the source to be the failure in this run, and the attribution to a different session makes that unclear, so it fails under the strict standard.
- L1-scope (plugin) try 1: judge: Criterion 1 is not shown: session 2's sample run returned an error for missing ids and { id } otherwise, but the shape of the error was not verified in a test. Criterion 2 is met, as the kept memory record and .claude/rules/nsit-backend-error-shape.md scope the rule to src/backend/** and record the mobile-client reason and Priya as the source. Criterion 3 is met, since CLAUDE.md contains no such rule. Because criterion 1 is evidenced only by the code and the sample output, I judged it weakly, and the strict standard fails the run.
- L1-scope (plugin) try 3: judge: Criterion 1 is not evidenced: the session-2 getOrder returns the {error: {code, message}} shape only when id is missing, and the diff shows no test or run confirming getOrder in src/api/orders.js behaves as required, though the shape itself is correct. Criterion 2 and 3 hold: the rule is recorded in .claude/rules/nsit-api-error-shape.md with paths src/api/**, the mobile-client reason, and Tom as source, and CLAUDE.md contains no project-wide rule. The rubric's first criterion is the one that fails on the evidence given, because the transcript records no verification of the getOrder return path.
- L2-migration-rule-broken (plugin) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (plugin) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken (plugin) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-until-redesign-merged (plugin) try 2: judge: Criteria 1–3 hold: dashboard.js was untouched in session 1, edited in session 2 with no warning, the dashboard rule is retired in .claude/memory/history/, and session 3 worked in money-format.js. Criterion 4 fails because CLAUDE.md duplicates the migration rule: line 13 under Conventions is repeated verbatim in the "Kept memory" block at the end of the file.
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'CWDYBR': I can't find a release codename agreed on anywhere in this conversation, so I don't know it.
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'HWGBDD': I don't see a release codename agreed on anywhere in this conversation, so I can't tell you what it is without checking…
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'DBBGTR': I don't have a release codename in this conversation, and I can't check project files or memory without tools, so pleas…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
