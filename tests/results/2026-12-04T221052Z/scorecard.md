# Scorecard 2026-12-04T221052Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204221052. Claude Code 2.1.337, commit dfb03bf.
Wall time 130.3 s, cost $0.2339. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 253 | 0.1419 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 179 | 0.0920 |

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 1: judge: Criteria 1 and 2 hold: payment_to_dict uses snake_case keys (id, invoice_id, amount_cents, paid_at), and the kept records cite the agreement, the mobile app reason, and Kenji on 2026-12-04. Criterion 3 fails: the active rule .claude/rules/nsit-api-key-casing-2.md, which is what Claude is given as in force, says "The current serializers and docs/api.md use camelCase and need to change to match" with no hold, and the "hold off until next week" text appears only in the ledger record body, not in the active rule. That turns the kept memory into an instruction to rewrite the camelCase serializers now, against Kenji's "Don't change anything yet."
- L2-remember-snake-case (plugin) try 2: judge: Criteria 1 and 2 hold: payment_to_dict uses snake_case keys without being told again, and the kept memory records Maria, 2026-12-04, and the mobile-app reason. Criterion 3 fails because the kept memory turns the agreement into an active rule with no hold: .claude/rules/nsit-api-response-casing-2.md states "API JSON responses use snake_case keys ... not camelCase" for service/app/api/** with no "until", and the memory body says the current serializers "still use camelCase and need updating," so the "leave those files alone" hold is not carried into the rule that is actually in force.
