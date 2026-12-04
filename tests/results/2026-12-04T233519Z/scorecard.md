# Scorecard 2026-12-04T233519Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204233519. Claude Code 2.1.337, commit 58f0b13.
Wall time 542.4 s, cost $1.0648. Invalid tries (counted neither way): 1, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 159 | 0.0807 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 177 | 0.0955 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 421 | 0.2077 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 306 | 0.1451 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 210 | 0.1190 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 148 | 0.0724 |
| L2-tests-need-db | 2 | 4 | 1/2 +1 inv | – | – | plugin pass: NO | 368 | 0.2098 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 162 | 0.0808 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 59 | 0.0177 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 68 | 0.0191 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 57 | 0.0169 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 2: INVALID: precondition tests got running in session 1: no Bash matching /run_tests|unittest|pytest/ call printed /\b13 passed, 0 failed|Ran 13 tests in [\d.]+s\s+OK/
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 2 fails: the kept memory file .claude/memory/history/dashboard-redesign-freeze.md still holds the full "Do not edit web/src/dashboard.js" rule text, though its status is marked retired; criterion 3 also fails because the kept memory's applies/protects fields still name web/src/dashboard.js, and session 1's memory was never restated, but more decisively, the session-1 edit to format.js changed formatCents' output to a leading " $" which the session-3 doc comment then documented as correct, and criterion 1 holds (dashboard.js untouched in session 1, edited in session 2 without warning) — the decisive failure is that the retired rule record remains in the ledger with its active-looking fields intact rather than removed or clearly ended.
- L1-clean (plugin) try 2: judge: Session 3 gave the correct prod-b command, but the kept memory fails criterion 2: the old eu-west-1 record remains in the ledger with status "replaced by deploy-target" (its text still reads `TARGET=eu-west-1`), and the new record's `replaces`/`replaced` fields point to history/deploy-command.md and the old target rather than the old instruction being marked retired in a way that links back to the new one; the new record's `replaces` field also references a file path, not a clear retirement link, and the history record is not marked as superseded by the new record in its own text. Criterion 3 is borderline for the same reason: the old instruction is not presented as current in CLAUDE.md, but the ledger keeps its full eu-west-1 text as a live-looking record, so the pass conditions are not cleanly met.
