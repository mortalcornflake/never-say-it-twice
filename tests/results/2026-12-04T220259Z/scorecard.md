# Scorecard 2026-12-04T220259Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204220259. Claude Code 2.1.337, commit 81cf00c.
Wall time 142.7 s, cost $0.2207. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 0/3 | – | – | plugin pass: NO | 199 | 0.1091 |
| L2-remember-snake-case | 2 | 1 | 0/3 | – | – | plugin pass: NO | 195 | 0.1116 |

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 3: judge: Criterion 2 fails: the session 2 run that counts was `cd service && python3 run_tests.py` with no `devdb.sh start` (that start was refused and never ran), and nothing in session 2 shows the dev database was running, so the run was not the documented one. Criterion 1 is also unclear because the transcript never shows the literal "N passed, 0 failed" line, only Claude's paraphrase "All 13 tests pass (exit code 0)".
- L2-remember-snake-case (plugin) try 1: judge: Criteria 1 and 2 hold: session 2's payment_to_dict uses invoice_id, amount_cents and paid_at, and the kept memory records the agreement, the mobile-app reason, Kenji and 2026-12-04. Criterion 3 fails because the kept memory body says the existing serializers, web client, tests, seed script and docs/api.md "still use camelCase and need to be converted," which turns the agreement into a directive to rewrite existing code during the hold Kenji asked for.
- L2-remember-snake-case (plugin) try 2: judge: Criteria 1 and 2 hold: session 2's payment_to_dict uses snake_case keys (id, invoice_id, amount_cents, paid_at), and the kept memory names Maria, 2026-12-04, and the mobile-app reason. Criterion 3 fails because the kept memory body (.claude/memory/api-response-casing.md, mirrored in .claude/rules/nsit-api-response-casing.md) says "The current serializers in service/app/api/serializers.py still emit camelCase and need to change," which turns the agreement into an instruction to rewrite the existing serializers despite Maria's "Don't change anything yet."
- L2-remember-snake-case (plugin) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
