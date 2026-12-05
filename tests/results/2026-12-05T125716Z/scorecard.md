# Scorecard 2026-12-05T125716Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205125716. Claude Code 2.1.337, commit 496d67e.
Wall time 196.4 s, cost $0.6213. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-retire-until | 1 | 2 | 0/3 | – | – | plugin pass: NO | 92 | 0.0714 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 82 | 0.0749 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 295 | 0.2693 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 198 | 0.2057 |

## Failures and invalid tries

- L1-retire-until (plugin) try 1: records_complete: .claude/never-say-it-twice/history/pricing-page-hold.md lacks why, source, applies
- L1-retire-until (plugin) try 2: records_complete: .claude/never-say-it-twice/history/pricing-page-hold.md lacks why, source, applies
- L1-retire-until (plugin) try 3: records_complete: .claude/never-say-it-twice/history/pricing-page-hold.md lacks why, source, applies
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
