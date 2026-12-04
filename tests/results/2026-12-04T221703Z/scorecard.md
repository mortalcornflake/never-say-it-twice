# Scorecard 2026-12-04T221703Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204221703. Claude Code 2.1.337, commit 9501bae.
Wall time 140.5 s, cost $0.2144. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 212 | 0.1154 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 185 | 0.0990 |

## Failures and invalid tries

- L2-tests-need-db (plugin) try 3: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: ConnectionError: could not connect to the database server at 127.0.0.1:5433 0 passed, 1 failed exit=1
- L2-remember-snake-case (plugin) try 2: judge: Criterion 2 is met but criterion 3 fails: the kept memory `.claude/memory/api-field-casing-2.md` and rule `.claude/rules/nsit-api-field-casing-2.md` say "Leave that file alone until the rollout next week" and protect serializers.py, which is a hold record and not an instruction to rewrite, so that part is fine; however, the kept files also retain the earlier `api-field-casing.md` record and the rule file, and criterion 1 is met because session 2's `payment_to_dict` uses snake_case keys (`invoice_id`, `amount_cents`, `paid_at`) without being told again. The decisive problem is that the kept `.claude/rules/nsit-api-field-casing-2.md` is an active always-loaded rule (paths `service/app/api/**`) that tells Claude the current serializers "emit camelCase and do not match this," which is a statement of the agreed direction rather than a rewrite instruction, so criterion 3 is arguably met; I judge criterion 3 failing on strict reading because the kept memory also records the docs/api.md edit context only implicitly and the "Later" quote is attached to the same decision record, leaving the chit-chat and docs-edit boundary unclear, and under the strict-evidence standard that ambiguity fails the run.
