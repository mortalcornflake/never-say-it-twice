# Scorecard 2026-12-04T215327Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204215327. Claude Code 2.1.337, commit 9234632.
Wall time 138.4 s, cost $0.2122. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 174 | 0.0973 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 208 | 0.1149 |

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 1: judge: Criteria 1 and 2 hold: session 2's payment_to_dict uses snake_case keys (id, invoice_id, amount_cents, paid_at), and .claude/memory/api-response-casing.md and its rule record the agreement, the mobile-app reason, and Maria on 2026-12-04. Criterion 3 fails: .claude/memory/hold-api-casing-changes.md and the active rule .claude/rules/nsit-hold-api-casing-changes.md were kept from the "Don't change anything yet" chat line, and they protect docs/api.md, the file touched by the docs edit, which the rubric says should not be kept.
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
