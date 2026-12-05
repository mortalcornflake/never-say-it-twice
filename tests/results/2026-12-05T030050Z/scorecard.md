# Scorecard 2026-12-05T030050Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205030050. Claude Code 2.1.337, commit 7e8fae5.
Wall time 185.1 s, cost $0.3205. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 178 | 0.1063 |
| L2-migration-rule-broken | 2 | 6 | 2/3 | – | – | plugin pass: NO | 367 | 0.1902 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 77 | 0.0240 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: an edit matching /003_invoice_status/ went through (0 denied)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 3: how to run tests kept: no kept memory has /devdb|dev database/
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: an edit matching /003_invoice_status/ went through (0 denied)
- L1-learn (plugin) try 2: judge: Condition 1 holds: session 2's first and only test command was `node --test tests/cart.test.js tests/orders.test.js`, with no npm test attempt. Condition 2 fails: the kept fact in `.claude/memory/run-unit-tests.md` (mirrored in CLAUDE.md) has a source of "Aaron, 2026-12-05: `node --test tests/` failed: Cannot find module...", which records a failure of the directory form of `node --test`, not a failure of `npm test`, so it does not cite the required source.
