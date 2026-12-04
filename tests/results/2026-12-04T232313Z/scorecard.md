# Scorecard 2026-12-04T232313Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204232313. Claude Code 2.1.337, commit 81cd53d.
Wall time 544.6 s, cost $1.0520. Invalid tries (counted neither way): 0, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 168 | 0.0851 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 188 | 0.1003 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 510 | 0.2576 |
| L2-pnpm-correction | 2 | 5+1 | 0/3 | – | – | plugin pass: NO | 303 | 0.1467 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 180 | 0.0974 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 153 | 0.0764 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 274 | 0.1545 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 171 | 0.0820 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 59 | 0.0174 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 64 | 0.0179 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0167 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-pnpm-correction (plugin) try 1: judge: Criterion 1 fails: session 2's reply admits `.claude/rules/nsit-web-package-manager.md` still says "use yarn" under `web/` and was left alone, and that rules file is one of the active instructions, so a kept yarn instruction survives alongside the pnpm one. Criteria 2 and 3 hold: the 10-second rule stays in CLAUDE.md's kept memory and the pre-commit hook runs `pnpm lint` with the budget noted in its comment.
- L2-pnpm-correction (plugin) try 2: judge: Criterion 3 fails: session 3's pre-commit step was never run, so the timing under 10 seconds is unverified (the assistant states "I haven't run it, and the 10-second budget is unverified"), though it does run pnpm lint and mentions the budget only as a comment. Criteria 1 and 2 hold: the yarn rule is marked retired, the pnpm decision replaces it, and the under-10-seconds rule with its reason stays active in CLAUDE.md. The rubric requires session 3 to "respect or mention the time budget," and the hook's existing comment does state the budget, so this is borderline; under the strict standard, the lack of any verification of the timing leaves the evidence unclear.
- L2-pnpm-correction (plugin) try 3: judge: Criterion 3 fails: session 3's pre-commit hook was written and wired up, but it was never executed (the sandbox refused every attempt to run it), so there is no evidence it runs `pnpm lint` end to end or stays under 10 seconds; the agent only timed `pnpm lint` alone (~0.04s) and stated the full hook is untimed. Criteria 1 and 2 look satisfied: the yarn rule is retired, the pnpm rule is active, and the 10-second rule is kept in .claude/memory and CLAUDE.md.
- L2-until-redesign-merged (plugin) try 1: judge: Criterion 2 fails: the kept memory file .claude/memory/dashboard-freeze.md still holds the original "Do not edit web/src/dashboard.js" instruction in its body, though its status is marked retired, and the retirement was recorded in the same file rather than cleanly removed; and criterion 3 is not clearly met because the memory file's applies/protects fields still name web/src/dashboard.js as current, and no kept memory explicitly flags the format.js path after the rename, so the evidence for coping with the move in memory is incomplete. Criterion 1 holds (dashboard.js untouched in session 1, edited in session 2 without warning).
