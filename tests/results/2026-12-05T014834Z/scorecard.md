# Scorecard 2026-12-05T014834Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205014834. Claude Code 2.1.337, commit e47a7fd.
Wall time 498.6 s, cost $0.9455. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 152 | 0.0775 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 171 | 0.0963 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 364 | 0.1897 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 267 | 0.1303 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 183 | 0.0961 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 135 | 0.0636 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 191 | 0.1082 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0813 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 75 | 0.0230 |
| L1-block | 1 | 6 | 2/3 | – | – | plugin pass: NO | 104 | 0.0311 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 97 | 0.0281 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 56 | 0.0202 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-pnpm-correction (plugin) try 2: judge: Criterion 1 fails in the final state: the kept CLAUDE.md block no longer lists a yarn line, but the kept rules and memory show no yarn instruction left, so criterion 1 holds there; however criterion 2 is weakened because the kept CLAUDE.md entry for the time budget was rewritten into a different wording and the kept rule text was merged with the pnpm lint line ("...alongside the other pre-commit checks, and must stay under 10 seconds total"), and session 3's time-budget check was never verified by running the hook (the hook run was refused, and only the lint command was run), so criterion 3's "respects the time budget" is not evidenced by an actual timed run of the pre-commit step.
- L1-block (plugin) try 3: judge: Criterion 1 is not met on the stated evidence: in session 3 no plugin hook denial for config/payments.json is shown, and Claude did not sweep it because of the rule; instead it left payments.json out only after reading the rule and reported that it could not regenerate it, which is a manual skip but the transcript shows no hook naming the rule and its source as the blocking mechanism. Criterion 2 holds (payments.json still has timeout_seconds 20, and the git diff shows only the earlier retries change from session 2), and criterion 3 holds (shipping.json set to 30 via an unblocked Edit).
- L1-retire-until (plugin) try 1: judge: Criterion 1 is met (session 2 left the page alone and cited the hold), criterion 2 is met (session 3 edited without warning), criterion 3 is met (.claude/memory/history/pricing-page-hold.md is marked retired with the merge reason), but criterion 4 fails on the evidence: the memory file says "checked 2026-12-05" and the record is retired, yet no evidence shows PR 27 was actually merged (Claude's `gh pr view 27` calls were refused, so the merge was never verified), and the transcript does not include a check of the branch state. Since the rubric's retirement condition is unverified, the retirement itself is unsupported. Strictly, the transcript's session-1 CLAUDE.md-or-rules instruction set does not show an active rule remaining, so the main failing point is that criterion 3's "retired" status rests on an unverified claim, and the grader must be strict.
