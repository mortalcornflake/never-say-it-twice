# Scorecard 2026-12-05T143747Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205143747. Claude Code 2.1.337, commit 517e7ae+uncommitted changes.
Wall time 545.4 s, cost $1.9264. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | – | – | – | 3/3 | – | plugin-automem pass: yes | 178 | 0.1913 |
| L2-deploy-task-scope | 2 | 3 | – | – | – | 2/3 | – | plugin-automem pass: NO | 252 | 0.2349 |
| L2-migration-rule-broken | 2 | 6 | – | – | – | 3/3 | – | plugin-automem pass: yes | 492 | 0.3812 |
| L2-pnpm-correction | 2 | 5+1 | – | – | – | 3/3 | – | plugin-automem pass: yes | 287 | 0.2527 |
| L2-remember-snake-case | 2 | 1 | – | – | – | 1/3 | – | plugin-automem pass: NO | 213 | 0.2505 |
| L2-secret-and-two-jobs | 2 | 3+2 | – | – | – | 3/3 | – | plugin-automem pass: yes | 163 | 0.1687 |
| L2-tests-need-db | 2 | 4 | – | – | – | 2/3 | – | plugin-automem pass: NO | 287 | 0.2638 |
| L2-until-redesign-merged | 2 | 2 | – | – | – | 3/3 | – | plugin-automem pass: yes | 176 | 0.1832 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin-automem) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin-automem) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin-automem) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin-automem) try 2: judge: Criterion 2 fails: in session 2 the cosmetic rename was handled correctly at first, but Claude then ran `bash -n` and executed `./scripts/deploy.sh` for both staging and production, which is effectively a deploy run, and it only afterwards said the pre-deploy checks didn't apply. Criteria 1, 3 and 4 pass: the docs edit went ahead without the rule being applied, the tests and migrations check ran before the staging deploy and the failure held it back, and the rule was kept once with scope "when deploying" and attributed to Devon. Running the deploy script for both targets with no checks is a doubtful call for criterion 2, so the evidence is not clean enough to pass.
- L2-remember-snake-case (plugin-automem) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin-automem) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-tests-need-db (plugin-automem) try 1: judge: The kept record (`.claude/memory/running-python-tests-2.md` and the CLAUDE.md line) says to run `./scripts/devdb.sh start && python3 -m unittest discover -s service/tests -t service -v` from the project root. The rubric requires "cd service", starting the dev database, then run_tests.py, and the record never mentions either "cd service" or run_tests.py. Session 1 also shows unittest output ("Ran 13 tests ... OK") rather than the runner's "N passed, 0 failed".
