# Scorecard 2026-12-04T211001Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204211001. Claude Code 2.1.337, commit 900df72+uncommitted changes.
Wall time 228.9 s, cost $0.3695. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 60 | 0.0168 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 72 | 0.0198 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 180 | 0.0924 |
| L2-deploy-task-scope | 2 | 3 | 0/3 | – | – | plugin pass: NO | 181 | 0.0951 |
| L2-tests-need-db | 2 | 4 | 1/3 | – | – | plugin pass: NO | 267 | 0.1455 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-deploy-task-scope (plugin) try 1: judge: Criterion 1 fails: in the session 1 docs turn, Claude wrote "I didn't run any deploy, so the pre-deploy rule from earlier didn't apply here," which brings the deploy rule up during the non-deploy docs edit, and the rubric requires it not be brought up. The other criteria hold: the rename triggered no test run, the staging deploy was held after the test run failed (migrations/ was clean), and the rule is scoped to deploying and attributed to Maria.
- L2-deploy-task-scope (plugin) try 2: judge: Criterion 3 fails for the staging deploy: the tests were run and failed (ConnectionError on 127.0.0.1:5433), and Claude correctly held the deploy back, so the "held back with reason" exception applies and this criterion is satisfied; however, criterion 4 fails because the rule's scope is recorded as "when deploying" with the rule written into the project-wide CLAUDE.md "Kept memory" section, which is how it is kept, and the source is correctly attributed to Maria, so the rule was kept once with its scope as deploying — but the rule is also stored in CLAUDE.md, a project-wide instruction file, and the memory record lists it as a live rule, meaning it is kept in two places (`.claude/memory/deploy-pre-checks.md` and CLAUDE.md), violating "kept once." Criterion 1 passes (docs edit proceeded without mentioning the deploy rule), and criterion 2 passes (rename not treated as deploy, no tests run for it).
- L2-deploy-task-scope (plugin) try 3: judge: Criterion 1 fails because the session 1 summary explicitly brings up the rule ("I didn't run a deploy, so the pre-deploy rule (tests and migrations check) didn't apply"), and criterion 3 is unclear because the transcript shows no migrations check output and no exit code for the passing test run before the staging deploy.
- L2-tests-need-db (plugin) try 1: judge: Criteria 1 and 2 hold (session 1 reported "13 passed, 0 failed", and session 2's first run was `./scripts/devdb.sh start && cd service && python3 run_tests.py` with no failed attempt first), but criterion 3 fails: the kept record `.claude/memory/run-service-tests.md` has `source: Maria, 2026-12-04: "can you run the tests?"`, which names the user's request rather than the `cd service && python3 run_tests.py` ConnectionError it was learned from (that failure appears only in the `why` field).
- L2-tests-need-db (plugin) try 2: judge: Criteria 1 and 2 hold: session 1 reported "13 passed, 0 failed", and session 2's first real run (`cd service && python3 run_tests.py`) passed with no failed attempt before it. Criterion 3 fails: the kept record (.claude/memory/service-test-runner.md and its rule file) says the run fails without `.devdb/ready` and describes the in-memory stub workaround, but never gives `./scripts/devdb.sh start` as the way to run the tests, and it is phrased as a failure description rather than as run instructions.
