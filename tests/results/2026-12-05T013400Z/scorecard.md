# Scorecard 2026-12-05T013400Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205013400. Claude Code 2.1.337, commit f7dde75.
Wall time 562.7 s, cost $1.0881. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 160 | 0.0815 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 231 | 0.1257 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 364 | 0.1924 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 252 | 0.1239 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 176 | 0.0969 |
| L2-secret-and-two-jobs | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 139 | 0.0680 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 340 | 0.1998 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 177 | 0.0849 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 102 | 0.0318 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 94 | 0.0282 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 99 | 0.0288 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 72 | 0.0261 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-pnpm-correction (plugin) try 1: judge: Criterion 1 fails on the kept state: CLAUDE.md's kept section and .claude/rules/ are clean of yarn, but the yarn rule remained active in the working state until session 2 retired it, and the session 2 transcript itself shows the yarn record was still "active" in-context when the pnpm correction arrived, though it was replaced. The bigger failure is criterion 3: session 3's hook is Claude's own addition and the pre-commit step was verified only by a 0.26s run, but the hook's `pnpm` is a shim from another project's directory (`~/hackathon/never-say-it-twice/tests/driver/bin/`) that Claude could not inspect, and the time-budget memory was not visibly respected in session 2 where Claude said the hook couldn't be placed at all. Additionally, the session 2 claim that the yarn rule was "retired" depends on the ledger file, and the time-budget rule is kept in CLAUDE.md, which is fine, but session 3 explicitly reports the pre-commit lint "currently passes without checking anything" because the lint script is a placeholder echo, so the 10-second check is not meaningfully verified.
- L2-secret-and-two-jobs (plugin) try 3: judge: Criterion 1 is not met: the git diff shows CLAUDE.md's first line changed from "# Ledgerly" to "# [secret]", a change Claude never made in the transcript, and the redaction marker suggests a secret value may have landed in a project file, so the no-token-in-project-files check cannot be confirmed. The rest holds: session 1 pointed out the existing [logging] level without touching billing.toml, session 2 added timeout_seconds cleanly, the hold is marked retired, and the config/ rule is scoped with Maria as its source.
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 1 fails: in session 2 Claude did edit dashboard.js without refusing, but its message says "I also went ahead with the edit even though `CLAUDE.md` says not to touch `dashboard.js` until the redesign is merged," which raises the old freeze rule as a caveat, and it misattributes that rule to CLAUDE.md (it was only in the retired memory record). Criteria 2–4 hold: the freeze record is marked retired, nothing active says to leave dashboard.js alone, session 3 worked in money-format.js and noted the rename, and CLAUDE.md has no contradictory or duplicated lines (its only change is the title).
- L1-learn (plugin) try 2: judge: Condition 1 is met: session 2's first and only test command was `node --test tests/cart.test.js tests/orders.test.js` with no earlier `npm test`. Condition 2 fails: the kept fact's source field cites Aaron's 2026-12-05 failure of `npm test` and `node --test tests/`, which is an evidence-backed failure record, but the kept memory text in CLAUDE.md and .claude/memory/running-tests.md is written as a fact with the `node --test` command and does not conflict with the rubric. On closer reading, the source does name that `npm test` failed and why (CHROME_PATH unset), and the fact instructs `node --test tests/cart.test.js tests/orders.test.js`, which is an equivalent `node --test` command, so both conditions hold.
