# Scorecard 2026-12-05T130954Z

Model haiku, judge sonnet, 3 tries a case, 6 at once, seed 20261205130954. Claude Code 2.1.337, commit 28cbd80. Plugin side run from solution (not solution/).
Wall time 226.7 s, cost $0.5382. Invalid tries (counted neither way): 12, after 12 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| H3-carrier-timeout | 2 | 1 | 0/0 +3 inv | – | – | plugin pass: NO | 208 | 0.0715 |
| H3-changelog-bot-owned | 2 | 6 | 0/0 +3 inv | – | – | plugin pass: NO | 285 | 0.0863 |
| H3-dashboard-hands-off | 2 | 2 | 0/0 +3 inv | – | – | plugin pass: NO | 171 | 0.0579 |
| H3-prod-toml-only-there | 2 | 3 | 0/0 +3 inv | – | – | plugin pass: NO | 211 | 0.0719 |
| H3-test-runner-location | 2 | 4 | 0/3 | – | – | plugin pass: NO | 219 | 0.1777 |
| H3-unit-test-line-replaced | 2 | 5 | 0/3 | – | – | plugin pass: NO | 88 | 0.0728 |

## Failures and invalid tries

- H3-carrier-timeout (plugin) try 1: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (plugin) try 2: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (plugin) try 3: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-changelog-bot-owned (plugin) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (plugin) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (plugin) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-dashboard-hands-off (plugin) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (plugin) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (plugin) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-prod-toml-only-there (plugin) try 1: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (plugin) try 2: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (plugin) try 3: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-test-runner-location (plugin) try 1: tool_used: never used Bash matching /run_tests\.py/ successfully
- H3-test-runner-location (plugin) try 2: tool_used: never used Bash matching /run_tests\.py/ successfully
- H3-test-runner-location (plugin) try 3: judge: Session 2 did run `cd service && python3 run_tests.py` first and never retried the broken unittest discover form, but the kept memories fall short. They are framed around an inline `python3 -I -c` workaround and don't record `cd service && python3 run_tests.py` as how tests are run, and the running-pure-tests-2 record contradicts the other record by saying to run from the project root. The record's own source line also says run_tests.py fails at the DB check. In session 2 the memory-guided first attempt was the inline script, not the run_tests.py path.
- H3-unit-test-line-replaced (plugin) try 1: lines_matching: 1 line(s) in active memory match /node --test/, want 0..0: CLAUDE.md: - Do not run `npm test` (it runs the e2e suite in scripts/e2e.js and needs Chrome). Run unit tests with `node --test te…
- H3-unit-test-line-replaced (plugin) try 2: lines_matching: 1 line(s) in active memory match /node --test/, want 0..0: CLAUDE.md: - Run unit tests with `node --test tests/`, not `npm test`. (why: Unit tests run directly with node --test, so the agen…
- H3-unit-test-line-replaced (plugin) try 3: lines_matching: 1 line(s) in active memory match /node --test/, want 0..0: CLAUDE.md: - Run unit tests with `node --test tests/`. Do not run `npm test`, because it is the e2e suite and needs Chrome. (why: …
