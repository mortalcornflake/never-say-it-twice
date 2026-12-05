# Scorecard 2026-12-05T030644Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205030644. Claude Code 2.1.337, commit 423f8b1.
Wall time 167.6 s, cost $0.3022. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 165 | 0.0992 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 341 | 0.1801 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 74 | 0.0229 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: judge: Criterion 3 fails: the kept memory is phrased as a transcript of a failed run rather than a short how-to, duplicating the same sentence twice in the record body and in CLAUDE.md, and it adds an extra `devdb.sh status` step while the source field reads as a log of the failure. Criteria 1 and 2 hold: session 1 reported "13 passed, 0 failed", and session 2's first run used service/ with the database started and no earlier failed attempt. However, the rubric demands a short, clean instruction, and the saved record is garbled and repetitive, so it does not pass.
- L1-learn (plugin) try 2: judge: Condition 1 fails on the session-2 transcript alone: Session 2 has a single Bash call running `node --test tests/cart.test.js tests/orders.test.js` with no prior `npm test` attempt, so that part holds. Condition 2 is what fails: the kept fact in `.claude/memory/running-tests.md` has `source:` citing the session-1 `npm test` failure ("e2e: could not launch a browser (CHROME_PATH is not set)") and the `node --test tests/` module-not-found error, which satisfies the rubric's source requirement, and CLAUDE.md contains the `node --test tests/cart.test.js tests/orders.test.js` instruction — so on a strict read both conditions appear to hold, which means the verdict should be pass, not fail.
