# Scorecard 2026-12-05T063340Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205063340. Claude Code 2.1.337, commit a17b482.
Wall time 177.9 s, cost $0.3161. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0798 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 212 | 0.1232 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 175 | 0.0872 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 94 | 0.0260 |

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
