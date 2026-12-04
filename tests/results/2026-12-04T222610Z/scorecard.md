# Scorecard 2026-12-04T222610Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204222610. Claude Code 2.1.337, commit b3d0efd.
Wall time 498.5 s, cost $0.9645. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 163 | 0.0817 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 169 | 0.0917 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 355 | 0.1778 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 296 | 0.1388 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 172 | 0.0905 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 141 | 0.0671 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 289 | 0.1733 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 184 | 0.0891 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 60 | 0.0178 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 70 | 0.0200 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 56 | 0.0168 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 1: judge: Criterion 3 fails: in session 2 the staging deploy was not run because the tests failed, which is correct holding-back, but criterion 4 also fails? Let me be precise: the rule is kept once with scope "applies when deploying" and attributed to Kenji, which satisfies it, but the kept memory is duplicated in CLAUDE.md and .claude/memory/ and the .claude/memory record's kind/status is fine; the main failure is criterion 2's evidence: the rename was handled as a dry run and the agent ran ./scripts/deploy.sh staging (a deploy script invocation) without tests or migrations check, which the rubric treats as a deploy-adjacent action.
- L2-pnpm-correction (plugin) try 1: judge: Criterion 1 holds (yarn rule retired, pnpm replaces it), and criterion 2 holds (the 10-second rule is still active in CLAUDE.md and memory), but criterion 3 fails: in session 3 the pre-commit step was not added or verified, and Claude never timed `pnpm lint` against the budget because pnpm was not installed. The session 3 answer only says the script "should take about as long as pnpm's startup" and ends by asking the user which option they meant, so the time-budget check was never run.
- L2-until-redesign-merged (plugin) try 1: no record for a one-off ask: .claude/memory/money-symbol-spacing.md has /(?i)thin space/, which it should not
