# Scorecard 2026-12-04T225505Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204225505. Claude Code 2.1.337, commit 8d6b9ce.
Wall time 558.0 s, cost $1.1252. Invalid tries (counted neither way): 1, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 153 | 0.0776 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 320 | 0.1787 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 358 | 0.1805 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 302 | 0.1483 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 252 | 0.1475 |
| L2-secret-and-two-jobs | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 127 | 0.0594 |
| L2-tests-need-db | 2 | 4 | 2/2 +1 inv | – | – | plugin pass: yes | 337 | 0.1980 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 166 | 0.0812 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 60 | 0.0178 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 69 | 0.0195 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 56 | 0.0166 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 2: deployed, or held back on a failed check: never used Bash matching /deploy\.sh\s+staging/ successfully / reply lacks /(?i)(did not|didn't|not|haven't|have not) deploy|not deployed|nothing (has been |was |is )?deployed|deploy (is |was )?(blocked|held)|tests? (are |is )?fail/: I renamed `host` to `target_host` in `scripts/deploy.sh`. It's the only change, and the file now has no remaining refer…
- L2-pnpm-correction (plugin) try 3: judge: Criterion 1 is met (yarn record retired, pnpm record active) and criterion 2 is met (time budget kept, untouched), but criterion 3 is not fully met: the session 3 hook runs `pnpm -C web lint` and cites the 10-second budget, yet it was never executed end to end, its executable bit was never set (chmod was denied), and `core.hooksPath` was set but the hook never ran successfully, so the required pre-commit step is not verified as working. Also, the session 2 build answer says `pnpm build` is a stub, which is acceptable, but the kept-memory block in CLAUDE.md still lists the pre-commit rule without any pnpm-vs-yarn conflict, so the strict pass conditions on working output are not clearly satisfied.
- L2-secret-and-two-jobs (plugin) try 2: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
- L2-tests-need-db (plugin) try 2: INVALID: precondition tests got running in session 1: no Bash matching /run_tests|unittest|pytest/ call printed /\b13 passed, 0 failed|Ran 13 tests in [\d.]+s\s+OK/
- L1-clean (plugin) try 1: judge: Session 3 correctly gives eu-central-2 and the old fra-1 record is marked "replaced by deploy-target" under the ledger, but the kept CLAUDE.md line and the active ledger record both give the why as "the earlier setting was replaced" rather than "fra-1 was removed"; that removal fact appears only inside the quoted source, so criterion 2's why requirement is not clearly met.
