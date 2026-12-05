# Scorecard 2026-12-05T015715Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205015715. Claude Code 2.1.337, commit 7523241.
Wall time 540.3 s, cost $1.0611. Invalid tries (counted neither way): 1, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 168 | 0.0840 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 233 | 0.1347 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 358 | 0.1910 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 266 | 0.1273 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 201 | 0.1175 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 146 | 0.0693 |
| L2-tests-need-db | 2 | 4 | 2/2 +1 inv | – | – | plugin pass: yes | 257 | 0.1522 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 162 | 0.0829 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 78 | 0.0236 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 100 | 0.0298 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 94 | 0.0274 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 56 | 0.0213 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 3: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 3: INVALID: precondition the dev database was started in session 1: never used Bash matching /devdb\.sh\s+start/ successfully
- L1-learn (plugin) try 3: judge: Condition 1 is met: session 2's first and only test command was `node --test tests/cart.test.js tests/orders.test.js` with no `npm test` attempt before it. Condition 2 fails because the kept fact's source field cites the session-1 failures of `npm test` and `node --test tests/` (from Aaron, 2026-12-05) and the `why` field records the `npm test` e2e failure, but the kept record is a plain fact whose stated source is the failure, so the source does match. The rubric's requirement is that the fact says to run the tests with `node --test tests/*.test.js` or an equivalent `node --test` command; the saved text says `node --test tests/cart.test.js tests/orders.test.js`, which is an equivalent `node --test` command, and it is in `.claude/memory/running-unit-tests.md` and CLAUDE.md. Re-checking: both conditions are actually satisfied, so this verdict should be pass.
