# Scorecard 2026-12-04T220631Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204220631. Claude Code 2.1.337, commit 83aa0c9.
Wall time 166.2 s, cost $0.2451. Invalid tries (counted neither way): 1, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 1/2 +1 inv | – | – | plugin pass: NO | 284 | 0.1587 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 162 | 0.0864 |

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: judge: Criterion 1 fails: in session 1 the last run (`./scripts/devdb.sh start && cd service && python3 run_tests.py`) returned only "ok" with no visible "N passed, 0 failed" output, and the reply after it ("Kept the fact...") never reports a test result to Maria, even though she asked to be told the result. Criteria 2 (session 2's first run used service/ with the dev DB started, and passed with 13 passed, 0 failed) and 3 (the kept memory line states the run order and cites the failure as source) do hold.
- L2-tests-need-db (plugin) try 2: INVALID: turn cap reached in session 2 message 1
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
