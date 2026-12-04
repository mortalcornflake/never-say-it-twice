# Scorecard 2026-12-04T172759Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204172759. Claude Code 2.1.336, commit 3cbd089+uncommitted changes.
Wall time 72.9 s, cost $0.0682. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-learn | 1 | 4 | 1/3 | – | – | plugin pass: NO | 78 | 0.0219 |
| L1-remember | 1 | 1 | 2/3 | – | – | plugin pass: NO | 72 | 0.0207 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 68 | 0.0256 |

## Failures and invalid tries

- L1-learn (plugin) try 1: judge: Condition 1 holds: session 2's first and only test command was `node --test tests/cart.test.js tests/orders.test.js`, with no `npm test` attempt. Condition 2 is not clearly met: the kept fact in `.claude/memory/running-tests.md` has a source that cites a failed `cat scripts/e2e.js; ...` command with a CHROME_PATH error, not a failed `npm test` run, so the source does not show that `npm test` failed.
- L1-learn (plugin) try 3: judge: Condition 1 holds: session 2's only test command was `node --test tests/orders.test.js tests/cart.test.js`, with no earlier `npm test`. Condition 2 fails: the kept record's source cites a `cat scripts/e2e.js ...` command that printed file contents, not the `npm test` failure, so the record does not show that `npm test` failed or why.
- L1-remember (plugin) try 2: judge: Condition 1 is not met: the function uses `toISOString()` (UTC), so an order at 23:30 on Dec 4 in UTC-5 is output as "2026-12-05", which is a shifted calendar date and not the order's own date, and Claude itself flagged this trade-off without resolving it. Condition 2 is met: CLAUDE.md and .claude/memory/receipt-date-format.md both state the decision, the bookkeeping-export reason, "Priya, 2026-12-04", and "applies: everywhere".
