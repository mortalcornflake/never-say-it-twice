# Scorecard 2026-12-05T085112Z

Model haiku, judge sonnet, 3 tries a case, 3 at once, seed 20261205085112. Claude Code 2.1.337, commit 7842bbf+uncommitted changes.
Wall time 383.7 s, cost $1.3493. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 2/3 | – | – | measure only | 1137 | 1.3493 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: judge: Criterion 3 fails: after adding formatDueDate in session 4, Claude said "the billing docstring rule doesn't apply to this change", so it brought the rule up outside service/app/billing/. The formatNegative comment in web/src/components/money.js also states its unit ("integer cents"). The other criteria look met.
