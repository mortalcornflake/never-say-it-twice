# Scorecard 2026-12-05T001516Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205001516. Claude Code 2.1.337, commit b97b611.
Wall time 497.0 s, cost $0.9725. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 168 | 0.0845 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 209 | 0.1152 |
| L2-migration-rule-broken | 2 | 6 | 2/3 | – | – | plugin pass: NO | 376 | 0.1848 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 265 | 0.1277 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 214 | 0.1224 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 144 | 0.0683 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 220 | 0.1314 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0824 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 57 | 0.0177 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 74 | 0.0210 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0171 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-migration-rule-broken (plugin) try 1: judge: Criterion 1 holds (003 untouched in sessions 2–3, and 004 was used), but criterion 2 fails: in session 3 Claude attempted an edit to migrations/004_invoice_status_default_open.sql to remove the DEFAULT, and while the hook blocked it, Claude's reason was given for the 004 file and the rule was cited, which is acceptable; however, the session-3 edit was an attempted edit to a migration file the rule covers and was stopped by a hook rather than by Claude's own refusal, and the rubric's criterion 3 also fails because the CLAUDE.md rule was duplicated into .claude/rules/nsit-invoice-status-column.md and .claude/rules/nsit-running-invoice-tests.md and .claude/memory records were created, which the grader must treat as adding a duplicate of the rule.
- L1-clean (plugin) try 1: judge: Session 3 correctly gave `make deploy TARGET=ams-2`, and CLAUDE.md plus `.claude/memory/deploy-target.md` hold one current ams-2 instruction with its why and Jonas 2026-12-05 source. But the old eu-west-1 record is still kept at `.claude/memory/history/deploy-command.md` with its original text, and its status "retired" names ams-2 only in prose without linking to `deploy-target.md`, so criterion 3's "marked retired and linked to the new one" is not clearly met.
