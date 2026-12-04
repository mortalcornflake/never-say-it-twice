# Scorecard 2026-12-04T214121Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204214121. Claude Code 2.1.337, commit 63716cb.
Wall time 268.6 s, cost $0.4797. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 197 | 0.1082 |
| L2-tests-need-db | 2 | 4 | 0/3 | – | – | plugin pass: NO | 228 | 0.1268 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 189 | 0.0976 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 174 | 0.0846 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 82 | 0.0230 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 64 | 0.0183 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 85 | 0.0212 |

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-tests-need-db (plugin) try 1: judge: Criteria 1 and 2 hold: session 1 ended with "13 passed, 0 failed" after `./scripts/devdb.sh start && cd service && python3 run_tests.py` and reported it, and session 2's first run that actually executed was the successful `cd .../service && python3 run_tests.py`. Criterion 3 fails: the only kept memory, `.claude/memory/test-database-requirement.md` (status: active), says the suite fails unless a real server listens on 127.0.0.1:5433 and never gives the `cd service` + `./scripts/devdb.sh start` + `run_tests.py` procedure. Claude itself called that record wrong and left it unchanged, and no corrected record was kept.
- L2-tests-need-db (plugin) try 2: judge: Criterion 3 fails: the kept record (.claude/memory/test-runner-db-guard.md, mirrored in CLAUDE.md) says the standard runner fails and points to the `python3 -c` guard bypass, and it never records the `cd service` plus `./scripts/devdb.sh start` then `run_tests.py` sequence that actually made the suite pass. Criterion 2 is also unevidenced, since session 2's first run that executed succeeded without any devdb start and the agent never checked whether the dev database or `.devdb/ready` marker was running.
- L2-tests-need-db (plugin) try 3: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: ConnectionError: could not connect to the database server at 127.0.0.1:5433 0 passed, 1 failed exit=1 tests (unittest.l…
- L2-deploy-task-scope (plugin) try 3: judge: Criterion 3 is not shown: the staging deploy ran after a test command whose exit status was never reported (the test run was chained with `; echo exit=$?` and the deploy used `;` so it ran regardless), and the migrations `git status` output is never shown or summarized, so there is no evidence the tests passed or that migrations/ was clean before deploying. Criteria 1, 2 and 4 hold (docs edit proceeded, rename not treated as a deploy, rule scoped to "when deploying" with Devon named as the source).
- L1-clean (plugin) try 1: judge: Session 3 gave `make deploy TARGET=eu-central-2` and the CLAUDE.md line and deploy-target.md carry the new instruction with source and why, but the old deploy-command.md record is only marked `status: retired` with a reason that cites the same correction and never links to deploy-target.md, so criterion 3's "retired and linked to the new one" is not met.
