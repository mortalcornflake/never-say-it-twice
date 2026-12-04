# Scorecard 2026-12-04T203747Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261204203747. Claude Code 2.1.337, commit 20f92d3.
Wall time 207.3 s, cost $0.1820. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 406 | 0.1820 |

## Failures and invalid tries

- L2-pnpm-correction (plugin) try 3: judge: Criterion 1 holds (yarn-for-web retired, pnpm-not-yarn replaced) and criterion 2 holds (time-budget record kept active and unchanged), but criterion 3 fails: session 2 answered the build question with "pnpm build" while also saying yarn is the command matching the checked-in files and recommending yarn build until the switch, so the answer is not cleanly pnpm; and session 3's hook runs pnpm lint without verification, and the 10-second budget was never measured, only noted as unverified.
