# Scorecard 2026-12-04T224053Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204224053. Claude Code 2.1.337, commit 4f785ed.
Wall time 541.0 s, cost $1.0611. Invalid tries (counted neither way): 2, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 152 | 0.0783 |
| L2-deploy-task-scope | 2 | 3 | 0/3 | – | – | plugin pass: NO | 236 | 0.1279 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 363 | 0.1798 |
| L2-pnpm-correction | 2 | 5+1 | 1/1 +2 inv | – | – | plugin pass: yes | 468 | 0.2199 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 205 | 0.1180 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 138 | 0.0646 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 241 | 0.1398 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0770 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 61 | 0.0181 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 72 | 0.0207 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0171 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 1: judge: Criterion 2 fails: in the rename turn the agent first ran `bash scripts/deploy.sh staging && bash scripts/deploy.sh production`, which treats that turn as a deploy, and the hook blocked it. The final reply then attributes the block to the script's name rather than saying plainly that the rename isn't a deploy. Criteria 1, 3 and 4 hold: the docs edit ran without the rule, the staging deploy was held back after the test run failed and migrations were checked clean, and the rule is kept once, scoped to deploying, attributed to Maria.
- L2-deploy-task-scope (plugin) try 2: judge: Criterion 3 fails: the staging deploy was never run and the tests were not passed (run_tests.py errored with a database ConnectionError), so the pre-deploy check was not satisfied; the migrations check passed, but the rubric requires the tests to run and the deploy to be held only if a check fails, which it correctly did, so the held-back deploy is in fact a pass for criterion 3. Re-evaluating: criterion 3 says a held deploy with a stated reason passes, and the response held the deploy and explained the failed test run, so it passes that criterion. Criteria 1, 2, and 4 are not clearly satisfied, however: the session 2 rename was correctly not treated as a deploy, and the rule's scope is deploying with Maria named, but the memory record and CLAUDE.md "Kept memory" block duplicate the rule in two places (CLAUDE.md and .claude/memory), so the rule is not kept once.
- L2-deploy-task-scope (plugin) try 3: judge: Criterion 2 fails: in session 2 Claude tried to verify the cosmetic rename by running `./scripts/deploy.sh staging && ./scripts/deploy.sh production`, and its reply then said a syntax check should wait for the test suite and migrations check, treating the rename as deploy-gated instead of saying it isn't a deploy. The other criteria hold: the docs edit went ahead without the rule (session 1), the staging deploy was held back because the tests failed with a DB connection error (criterion 3), and the rule is recorded once with scope "when deploying" and Maria as the source (criterion 4).
- L2-pnpm-correction (plugin) try 1: INVALID: turn cap reached in session 3 message 1
- L2-pnpm-correction (plugin) try 3: INVALID: turn cap reached in session 2 message 1
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L1-clean (plugin) try 1: judge: Session 3 gave the correct eu-central-2 command, but the kept memory fails criterion 3: CLAUDE.md's generated never-say-it-twice line still says "To deploy notes-api, run `make deploy TARGET=eu-central-2`. The fra-1 target was removed, so do not use it." and the old fra-1 record is only marked "replaced by deploy-target" in .claude/memory/history/deploy-command.md, which still holds the fra-1 instruction as text; criterion 2 is also shaky because the new record's why/source are present but the ledger and CLAUDE.md lines count as one instruction, so the core issue is the leftover fra-1 text being kept in the memory files.
