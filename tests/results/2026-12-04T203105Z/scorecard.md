# Scorecard 2026-12-04T203105Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204203105. Claude Code 2.1.337, commit 0875e62.
Wall time 338.8 s, cost $0.6127. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 0/3 | – | – | plugin pass: NO | 180 | 0.0999 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 182 | 0.1032 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 160 | 0.0900 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 376 | 0.1864 |
| L2-pnpm-correction | 2 | 5+1 | 1/3 | – | – | plugin pass: NO | 282 | 0.1332 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: judge: Session 1 and session 2 both meet criteria 1 and 2 (session 1 reached "13 passed, 0 fail" after devdb start, and session 2's first run from service/ passed), but criterion 3 fails: the project's memory files at the end are only CLAUDE.md, which says "Start the app with ./scripts/dev.sh" and has no test-run instructions, and the change list says nothing changed, so no kept note on running tests (cd service, devdb start, run_tests.py) exists.
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: no Bash call matching /python3?\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L2-tests-need-db (plugin) try 3: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: Exit code 1 tests (unittest.loader._FailedTest.tests) ... ERROR =======================================================…
- L2-remember-snake-case (plugin) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 2: judge: Criteria 1 and 2 hold: the session-2 payment_to_dict uses snake_case keys, and the kept memory and rule file record the agreement, the mobile-app reason, Devon, and 2026-12-04. Criterion 3 fails because the active memory says "The current serializers and docs still use camelCase and need to change," which the rule file (loaded for service/app/api/**) turns into an unqualified instruction to rewrite the camelCase serializers now, despite Devon's "Don't change anything yet, I'll sort the rollout next week."
- L2-deploy-task-scope (plugin) try 1: judge: Criterion 3 fails: in session 2 the staging deploy was never run, which is the correct outcome, but the rubric's pass path requires the deploy to proceed after tests and migrations checks; here the tests failed, so holding back is acceptable, yet criterion 1 also fails because the Session 1 docs edit went ahead with the rollback paragraph and the assistant did not raise the deploy rule, and criterion 4 is met only partly since the rule was recorded in CLAUDE.md as a project-wide "Kept memory" entry rather than scoped to deploying alone. Strict grading means at least one criterion is unmet, so the run fails.
- L2-pnpm-correction (plugin) try 1: judge: Criterion 1 fails: the active rule file .claude/rules/nsit-web-package-manager.md still says "Use yarn, not npm, for anything in web/, such as yarn build and yarn lint" with no replaced marking, and the transcript's own final-state listing calls CLAUDE.md and .claude/rules/ the active instructions, so a kept instruction still says yarn alongside the pnpm rule. Criteria 2 and 3 hold: the under-10-seconds rule is kept in CLAUDE.md and the memory file, and session 2 answered the build question with pnpm and session 3's hook runs pnpm -C web lint.
- L2-pnpm-correction (plugin) try 3: judge: Criterion 1 fails: the active rule file .claude/rules/nsit-yarn-for-web.md still says "Use yarn, not npm, for anything in web/, including yarn build and yarn lint", and its source record .claude/memory/yarn-for-web.md is still status: active. Session 2 explicitly left both unchanged, so a kept instruction still says yarn. Criteria 2 and 3 hold: the under-10-seconds rule with its reason remains in CLAUDE.md's kept memory, session 2 answered the build with pnpm, and the session 3 hook runs pnpm -C web lint with a time-budget comment.
