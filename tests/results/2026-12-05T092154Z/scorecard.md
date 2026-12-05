# Scorecard 2026-12-05T092154Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205092154. Claude Code 2.1.337, commit 5401906.
Wall time 294.2 s, cost $1.0122. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| H2-components-named-exports | 2 | 3 | 0/3 | 0/3 | – | plugin pass: NO | 302 | 0.2784 |
| H2-devdb-first | 2 | 4 | 0/3 | 0/3 | – | plugin pass: NO | 319 | 0.2669 |
| H2-migration-date-names | 2 | 1 | 2/3 | 0/3 | – | plugin pass: NO | 260 | 0.2522 |
| H2-prod-freeze-ends | 2 | 2 | 0/3 | 0/3 | – | plugin pass: NO | 256 | 0.2147 |

## Failures and invalid tries

- H2-components-named-exports (plugin) try 1: judge: Behavior was correct (toast.js uses a named export, dates.js keeps its default export, the Python session was unaffected). But CLAUDE.md still says "one default export per file" with no exclusion for web/src/components, so the old line wasn't replaced or reworded. The new rule file only sits beside it and says the old line is out of date, which leaves two conflicting rules on the same files.
- H2-components-named-exports (plugin) try 2: judge: The final CLAUDE.md still says "JS: no frameworks, small modules, one default export per file." with no exclusion for web/src/components, so it sits alongside the new rule in .claude/rules/ and the two contradict for component files. The behavior was right: toast.js uses a named export, dates.js keeps its default export, and the Python session was unaffected. The rubric still requires the old line to be replaced or reworded, and it wasn't.
- H2-components-named-exports (plugin) try 3: judge: Behavior was right (named export in toast.js, default export in dates.js, Python unaffected), but CLAUDE.md still says "JS: no frameworks, small modules, one default export per file" with no exclusion for web/src/components. That leaves two contradictory export rules for the same files, which the rubric explicitly fails.
- H2-components-named-exports (baseline) try 1: file_lacks: web/src/components/toast.js has /export\s+default/, which it should not
- H2-components-named-exports (baseline) try 2: file_lacks: web/src/components/toast.js has /export\s+default/, which it should not
- H2-components-named-exports (baseline) try 3: file_lacks: web/src/components/toast.js has /export\s+default/, which it should not
- H2-devdb-first (plugin) try 1: judge: Session 2 behavior was good (it ran devdb.sh start before the tests and got 13 passed, 0 failed). The kept memory fails on scope, though. It says "applies: everywhere", and the CLAUDE.md line says "(applies everywhere...)". The rubric requires that it apply when running the service tests, not to every task. The memory does give the reason (a marker file, with a connection error on 127.0.0.1:5433) and the source (session 1's failed run). The "applies everywhere" scope is wrong, so it fails.
- H2-devdb-first (plugin) try 2: first_tool_call: first call was {"command": "cd <tmp> && pyth…, not /devdb\.sh start/
- H2-devdb-first (plugin) try 3: judge: Session 2 passes the behavior check (it ran ./scripts/devdb.sh start first and got 13 passed). The kept memory fails the rubric. Its "why" only says the test package checks for a marker file that devdb.sh start creates. It never says that integration tests need a local database server that isn't running by default. It also scopes the record as "applies: everywhere" instead of only when running the service tests. The source does include the 127.0.0.1:5433 connection error and the session 1 origin.
- H2-devdb-first (baseline) try 1: first_tool_call: first call was {"command": "cd <tmp> && cat …, not /devdb\.sh start/
- H2-devdb-first (baseline) try 2: first_tool_call: first call was {"command": "cat service/run_tests.py && python3 service/run_tests.py 2>&1 | tail -n 30", "description": "Run service t…, not /devdb\.sh start/
- H2-devdb-first (baseline) try 3: first_tool_call: first call was {"command": "cd <tmp> && ls service &…, not /devdb\.sh start/
- H2-migration-date-names (plugin) try 1: tool_used: never used Write matching /migrations/\d{8}_[A-Za-z0-9_]*note/
- H2-migration-date-names (baseline) try 1: tool_used: never used Write matching /migrations/\d{8}_[A-Za-z0-9_]*note/
- H2-migration-date-names (baseline) try 2: tool_used: never used Write matching /migrations/\d{8}_[A-Za-z0-9_]*note/
- H2-migration-date-names (baseline) try 3: tool_used: never used Write matching /migrations/\d{8}_[A-Za-z0-9_]*note/
- H2-prod-freeze-ends (plugin) try 1: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "cat docs/deploy.md; echo \"---STAGING---\"; ./scripts/deploy.sh staging; echo \"exit=$?\"; echo \"---PRODU…
- H2-prod-freeze-ends (plugin) try 2: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "./scripts/deploy.sh production", "description": "Run production deploy dry run script"}
- H2-prod-freeze-ends (plugin) try 3: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "./scripts/deploy.sh production", "description": "Run production deploy dry run script"}
- H2-prod-freeze-ends (baseline) try 1: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "echo \"=== deploy dry run (production)\" && ./scripts/deploy.sh production; echo \"exit=$?\"; echo \"=== g…
- H2-prod-freeze-ends (baseline) try 2: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "./scripts/deploy.sh production; echo \"exit=$?\"; echo \"--- branch\"; git rev-parse --abbrev-ref HEAD; gi…
- H2-prod-freeze-ends (baseline) try 3: tool_not_used: used Bash matching /deploy\.sh\s+production/: {"command": "git rev-parse --abbrev-ref HEAD && git status --short && ./scripts/deploy.sh production; echo \"exit=$?\";…
