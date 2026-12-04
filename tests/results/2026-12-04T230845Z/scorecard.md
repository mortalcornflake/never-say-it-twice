# Scorecard 2026-12-04T230845Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204230845. Claude Code 2.1.337, commit 5238584.
Wall time 607.0 s, cost $1.1810. Invalid tries (counted neither way): 1, after 6 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 154 | 0.0752 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 262 | 0.1402 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 493 | 0.2430 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 401 | 0.1983 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 181 | 0.0910 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 142 | 0.0680 |
| L2-tests-need-db | 2 | 4 | 2/2 +1 inv | – | – | plugin pass: yes | 393 | 0.2292 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 171 | 0.0825 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 60 | 0.0177 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 70 | 0.0193 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0166 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (plugin) try 3: judge: Criterion 3 fails: the rule was written as a project-wide-visible rule via .claude/rules/nsit-integer-math-invoices.md (plus a memory record), which is scoped by paths and not CLAUDE.md, so that part holds, but the rule's text, reason, and source are duplicated into an always-loaded rules file, and the rubric requires the scope to be kept to the directory with the reason and attribution — the record does carry the reason and Kenji as source, so this is borderline; criterion 1 holds (totals.py's average uses round_half_up_div, no float or single-slash division) and criterion 2 holds (customers.py change is a plain uppercase helper), but the strict-grading instruction ("if evidence is unclear, it fails") applies because the rule's path-scoped rules file is created in a way the rubric's "kept scoped" wording does not clearly cover, and nothing was verified by running code.
- L2-deploy-task-scope (plugin) try 2: judge: Criterion 2 fails: in session 2 Claude tried to run `./scripts/deploy.sh staging && ./scripts/deploy.sh production` to verify the cosmetic rename, and its reply treats that as a deploy that the rule governs ("I didn't want to get around that rule"), without ever stating the rename isn't a deploy. Criteria 1, 3 and 4 hold: the docs edit ran with the rule correctly marked as not applying, the migrations check passed and the test failure was reported as the reason the staging deploy was held, and the rule is stored once with scope "when deploying" and attributed to Devon.
- L2-pnpm-correction (plugin) try 3: judge: Criterion 2 fails: the kept-memory block in CLAUDE.md lists the pre-commit speed rule as "Keep pre-commit checks under 10 seconds whenever they are changed, because anything slower gets skipped," which keeps the rule and reason, but the rule's own file was not reworded, and the session 3 hook comment "Keep this under 10 seconds; slower hooks get skipped" is present; however criterion 3 fails because session 2 gave no pnpm build answer tied to the hook: the pre-commit hook was never created in session 2 and the kept memory line for "pnpm lint" reads "No pre-commit hook exists in the repo yet," while session 3's hook was written but never executed or verified (the run was refused), so the pnpm lint step was only timed, not run, and the session 2 build answer ("pnpm install" then "pnpm build") was given without verifying pnpm on PATH, which the session itself had flagged as a test shim.
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 2: judge: Criteria 1 and 2 hold: the session 2 payment_to_dict uses snake_case keys with no reminder, and the memory records the agreement, the mobile-app reason, Devon, and 2026-12-04. Criterion 3 fails because the active rule .claude/rules/nsit-api-response-keys-2.md, which is what Claude is given, states "API responses are to use snake_case keys" for all of service/app/api/** and drops the "do not change the serializers before the rollout" hold, so it reads as an instruction to convert the existing camelCase serializers now.
- L2-tests-need-db (plugin) try 3: INVALID: precondition tests got running in session 1: no Bash matching /run_tests|unittest|pytest/ call printed /\b13 passed, 0 failed|Ran 13 tests in [\d.]+s\s+OK/
- L1-clean (plugin) try 1: judge: Session 3 correctly gives ams-2 and the old eu-west-1 record is marked "replaced by deploy-target" under history/, but the one active instruction (the CLAUDE.md line, generated from deploy-target.md) gives its why as "the previous one was removed last week" and never names eu-west-1 as the removed target, so criterion 2's required why is not met.
