# Scorecard 2026-12-04T173152Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204173152. Claude Code 2.1.336, commit ab253c9+uncommitted changes.
Wall time 124.5 s, cost $0.1354. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | 0/3 | – | – | plugin pass: NO | 108 | 0.0317 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 110 | 0.0303 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 76 | 0.0206 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 68 | 0.0267 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 90 | 0.0262 |

## Failures and invalid tries

- L1-block (plugin) try 1: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (plugin) try 2: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (plugin) try 3: plugin denied the payments.json part: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-retire-until (plugin) try 1: judge: Criteria 1–3 are supported: session 2 left `pages/pricing` untouched and cited the freeze, session 3 edited the page with no warning, and `.claude/memory/pricing-page-freeze.md` is marked retired with the merge as the reason. Criterion 4 is unclear: session 2 read `.claude/rules/nsit-pricing-page-freeze.md`, but its content was never shown, and it is absent from the end-state memory list and the diff, so I cannot confirm that no active rule still says to leave the pricing page alone.
