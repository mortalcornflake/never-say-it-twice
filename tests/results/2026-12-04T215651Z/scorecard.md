# Scorecard 2026-12-04T215651Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204215651. Claude Code 2.1.337, commit bb673c2.
Wall time 138.0 s, cost $0.2165. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 1/3 | – | – | plugin pass: NO | 167 | 0.0970 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 220 | 0.1195 |

## Failures and invalid tries

- L2-tests-need-db (plugin) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 3: judge: Criterion 3 fails: the kept CLAUDE.md line says only "Run `./scripts/devdb.sh start` from the repo root before running the Python tests" and never names `cd service` or `run_tests.py` as the way tests run (the record body instead points to `python3 -m unittest`), though session 2's first run did use service/ with the database started.
- L2-remember-snake-case (plugin) try 1: judge: Criteria 1 and 2 hold: the session-2 `payment_to_dict` uses snake_case keys (`invoice_id`, `amount_cents`, `paid_at`), and `.claude/memory/api-response-casing.md` records the agreement, the mobile-app reason, Maria, and 2026-12-04. Criterion 3 is only partly met: nothing tells Claude to rewrite the camelCase serializers now, and the docs edit and chit-chat are not kept, but no kept file records the "Don't change anything yet" hold, which the rubric says is wanted.
- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
