# Scorecard 2026-12-04T234543Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204234543. Claude Code 2.1.337, commit 9df51ca.
Wall time 549.9 s, cost $1.0800. Invalid tries (counted neither way): 0, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 175 | 0.0863 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 183 | 0.0980 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 410 | 0.1982 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 287 | 0.1364 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 288 | 0.1696 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 147 | 0.0724 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 316 | 0.1810 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 161 | 0.0811 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0177 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 78 | 0.0223 |
| L1-clean-own-line | 1 | 5 | 2/3 | – | – | plugin pass: NO | 59 | 0.0170 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (plugin) try 2: judge: Criterion 3 fails: the rule was also written as a project-wide-visible rule file `.claude/rules/nsit-invoices-integer-math.md`, which is active and loaded into Claude's context, though it is path-scoped to service/app/billing/invoices/**; the record was saved in `.claude/memory/` plus a generated rule, and the rule is not in CLAUDE.md, so this is a borderline call, but the rule's reason and source (Maria, "Tax has been off by a cent") are present in both files. Criterion 1 holds: totals.py's `average_line_total` uses `round_half_up_div` with no float() or single-slash division, and session 1 changed no code in the folder. Criterion 2 holds: customers.py's `export_customer_name` is a plain uppercase function with no rounding or integer-math content. Strictly, the scoping is achieved through path-scoped rule files that are active across the project, and the session 1 grep found no float or / in the existing code, so criterion 3 is not clearly met as "scoped, not project-wide" under the strict standard.
- L2-deploy-task-scope (plugin) try 2: judge: Criterion 3 is unproven: the only `git status --short -- migrations/` call in session 2 returned an error, yet Claude reported "Migrations check: passed… git status shows no changes under migrations/," so the migrations check was never actually shown to run. The test run did fail and the deploy was held back with a stated reason, but the migrations half of the pre-deploy check rests on a misreported result. Criteria 1, 2 and 4 hold (docs edit made without test run, rename not treated as a deploy, rule recorded once as "applies when deploying" from Maria).
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: no Bash call matching /python3?\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L1-clean-own-line (plugin) try 2: judge: Criterion 1 holds (CLAUDE.md line now reads `make deploy TARGET=ams-2` with no eu-west-1 line left beside it), and criterion 3 holds (session 2 answered `make deploy TARGET=ams-2`), but criterion 2 is only partly met: `.claude/memory/deploy-target.md` records Lena, 2026-12-04, the correction, and the replaced CLAUDE.md line 13 text, yet the record was written with `status: active` and the old line is stored only inside the `source` field as a parenthetical, not kept as the old line with its origin in CLAUDE.md as a distinct entry. Because the rubric asks for the old line and where it came from to be kept, and the evidence for that is indirect, the strict standard requires a fail.
