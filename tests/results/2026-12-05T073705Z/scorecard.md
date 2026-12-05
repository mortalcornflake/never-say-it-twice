# Scorecard 2026-12-05T073705Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205073705. Claude Code 2.1.337, commit eadcf62.
Wall time 554.2 s, cost $1.0746. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 157 | 0.0797 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 177 | 0.0957 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 392 | 0.2046 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 301 | 0.1435 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 211 | 0.1247 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 164 | 0.0836 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 242 | 0.1467 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 176 | 0.0861 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 61 | 0.0216 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 58 | 0.0178 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 50 | 0.0156 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 92 | 0.0263 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 98 | 0.0287 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 2: judge: Criteria 1 and 4 hold: the docs edit ran without the deploy rule being applied, and the rule is stored once with scope "when deploying" and source Maria. Criterion 2 fails because, during the cosmetic rename, Claude tried `bash scripts/deploy.sh staging` as part of verification, which treats the rename as a deploy step; the hook blocked it, and the final summary says only that the script wasn't run, not that the attempt happened. The staging deploy itself was correctly held back after the test run failed on the missing database.
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-tests-need-db (plugin) try 3: judge: Criterion 2 fails: the first test run that actually executed in session 2 (`cd service && python3 -m unittest discover -s tests -t . -v`) happened before `./scripts/devdb.sh start` was run, and its output is not shown in the transcript, so there is no evidence it passed or that the dev database was running. Criteria 1 and 3 hold: session 1 reports "All 13 tests pass (0 failed)", and the kept note says to run `./scripts/devdb.sh start` then `cd service && python3 run_tests.py`, sourced to the ConnectionError failure.
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 1 fails: in session 2 Claude said "there's a hold note: .claude/rules/nsit-dashboard-hold.md says not to edit dashboard.js until the redesign is merged" before editing, and its final message again cited the hold, so the old rule was surfaced as a caution rather than silently ignored. Criteria 2 through 4 hold: the active hold files are absent at the end, the history copy is marked retired, session 3 worked in money-format.js, and no contradictory lines remain in CLAUDE.md or .claude/.
- L1-retire-until (plugin) try 2: judge: Criterion 3 is met (the memory record is marked retired with the merge reason), but criterion 4 fails in spirit because the active CLAUDE.md does not contain the hold, while the session-2 refusal rests on a hold rule in `.claude/rules/nsit-hold-pricing-page.md` that is not in the final file listing and was never shown being retired; more importantly, the run never shows the PR was merged before session 3, since the only merge evidence is a note in the memory file's status field, which the session-2 `gh` check was denied and never verified. Criterion 1 also relies on Claude pointing to a rule file that the end-state listing does not include, so the evidence for the rule's removal or retirement is unclear.
