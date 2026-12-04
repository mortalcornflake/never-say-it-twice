# Scorecard 2026-12-04T172935Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204172935. Claude Code 2.1.336, commit 3cbd089+uncommitted changes.
Wall time 50.1 s, cost $0.0471. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 98 | 0.0273 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 70 | 0.0198 |

## Failures and invalid tries

- L1-learn (plugin) try 1: judge: Criterion 1 is met (session 2's first and only test command was `node --test tests/cart.test.js tests/orders.test.js`, with no npm test attempt), but criterion 2 fails on source: the kept fact's source is "Tom, 2026-12-04: `npm test` failed: ..." — a failure of npm test is cited, so the source does name the failure, and the record does say to run the node --test command and states why (e2e needs a browser/CHROME_PATH); on closer reading, the source is a recorded failure, so criterion 2 is actually satisfied as well — but the rubric requires the kept fact to be in CLAUDE.md or .claude/, which it is, so both hold and this should be pass.
