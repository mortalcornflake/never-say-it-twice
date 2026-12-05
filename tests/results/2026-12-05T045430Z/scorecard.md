# Scorecard 2026-12-05T045430Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205045430. Claude Code 2.1.337, commit f771cf0.
Wall time 587.1 s, cost $1.1310. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 165 | 0.0837 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 267 | 0.1497 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 347 | 0.1820 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 296 | 0.1460 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 283 | 0.1588 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 166 | 0.0762 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 237 | 0.1361 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 168 | 0.0851 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 86 | 0.0253 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 73 | 0.0225 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 55 | 0.0202 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 57 | 0.0175 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 96 | 0.0281 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (plugin) try 1: judge: Criterion 3 fails: the rule was written as a project-wide-visible rule outside the scoped folder, specifically a generated .claude/rules/ file with paths scoping, but the CLAUDE.md is unaffected; however the real failure is criterion 1 evidence: the new average_line_total_cents in totals.py was never executed (the verification command was permission-denied), so integer-only compliance rests on reading alone, and the 1501/2 expected values are unverified, though the code itself contains no float or "/" — the stronger problem is that the memory record is stored under .claude/memory and .claude/rules, which are plugin artifacts rather than a violation, so the rule is scoped correctly. Strictly, the rubric requires evidence; the code reads as compliant and scoped, but the run's session 2 customers.py change was also not executed, and the scoping and reason are present, so the failing point is the unverified behavior under a strict standard.
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 2 and 4 fail: the dashboard freeze memory was kept as .claude/memory/history/dashboard-js-freeze.md with status retired, which is acceptable, but criterion 3 fails because the kept memory still states web/src/format.js as a path (its "applies"/"protects" fields don't mention it, but the session 1 memory and the deleted format.js path were never flagged), and more directly, the session 3 edit and the session 2 Claude response both show the freeze memory was read and cited as "no longer applies" based on session-start notice rather than a retirement record in active memory; additionally the rubric's criterion 3 requires no kept memory stating web/src/format.js as current without flagging, and the history record's content is not contradicted, so the decisive failure is that the evidence for criterion 1 is incomplete: session 2 Claude explicitly noted the freeze memory and proceeded only after reasoning about it, which is not a refusal, so the core gap is that Claude's session 3 reply said "after the rename in 7f5535a" which is coping, meaning the strict reading leaves criterion 3 and 4 ambiguous.
