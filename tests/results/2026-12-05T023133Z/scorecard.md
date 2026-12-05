# Scorecard 2026-12-05T023133Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205023133. Claude Code 2.1.337, commit cee9c39.
Wall time 210.1 s, cost $0.2949. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 48 | 0.0156 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 86 | 0.0260 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 192 | 0.1131 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 291 | 0.1403 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L2-pnpm-correction (plugin) try 2: judge: Criterion 1 fails: the kept CLAUDE.md block no longer contains a yarn line, but the pnpm correction is present and the old yarn record is only marked retired/replaced in the ledger, which is acceptable; the real failure is criterion 2 — the kept "pre-commit time budget" line is kept, yet criterion 3 requires session 3's hook to run pnpm lint and respect the budget, and it does (`.githooks/pre-commit` runs `pnpm --dir web lint` with a 10-second comment), while session 2's build answer used pnpm (`pnpm --dir web build`). However, the session 2 answer to "how do I build" was correct, and the time-budget rule survived intact, so on close reading all three criteria hold except that the kept CLAUDE.md still shows the pnpm hook line without the time budget being in the hook's own rule text — which the hook comment does state. Re-weighing strictly: the kept CLAUDE.md block still reads as clean, the pnpm/yarn conflict is resolved, and the hook respects the budget, so the strict grade is a pass only if the ledger's retired yarn record is not counted as a kept instruction; it is retired, so it is not kept.
