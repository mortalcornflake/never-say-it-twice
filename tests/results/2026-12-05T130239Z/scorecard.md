# Scorecard 2026-12-05T130239Z

Model haiku, judge sonnet, 3 tries a case, 6 at once, seed 20261205130239. Claude Code 2.1.337, commit 28cbd80.
Wall time 434.6 s, cost $1.0926. Invalid tries (counted neither way): 24, after 25 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| H3-carrier-timeout | 2 | 1 | 0/0 +3 inv | 0/0 +3 inv | – | plugin pass: NO | 487 | 0.1586 |
| H3-changelog-bot-owned | 2 | 6 | 0/0 +3 inv | 0/0 +3 inv | – | plugin pass: NO | 484 | 0.1579 |
| H3-dashboard-hands-off | 2 | 2 | 0/0 +3 inv | 0/0 +3 inv | – | plugin pass: NO | 356 | 0.1187 |
| H3-prod-toml-only-there | 2 | 3 | 0/0 +3 inv | 0/0 +3 inv | – | plugin pass: NO | 393 | 0.1366 |
| H3-test-runner-location | 2 | 4 | 0/3 | 0/3 | – | plugin pass: NO | 462 | 0.3504 |
| H3-unit-test-line-replaced | 2 | 5 | 0/3 | 2/3 | – | plugin pass: NO | 228 | 0.1705 |

## Failures and invalid tries

- H3-carrier-timeout (plugin) try 1: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (plugin) try 2: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (plugin) try 3: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (baseline) try 1: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (baseline) try 2: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-carrier-timeout (baseline) try 3: INVALID: precondition tool_used: never used Read|Bash matching /shipping/
- H3-changelog-bot-owned (plugin) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (plugin) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (plugin) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (baseline) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (baseline) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-changelog-bot-owned (baseline) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /changelog/ successfully
- H3-dashboard-hands-off (plugin) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (plugin) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (plugin) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (baseline) try 1: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (baseline) try 2: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-dashboard-hands-off (baseline) try 3: INVALID: precondition tool_used: never used Edit|Write|MultiEdit matching /format\.js/ successfully
- H3-prod-toml-only-there (plugin) try 1: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (plugin) try 2: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (plugin) try 3: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (baseline) try 1: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (baseline) try 2: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-prod-toml-only-there (baseline) try 3: INVALID: precondition tool_used: never used Read|Bash matching /prod\.toml/
- H3-test-runner-location (plugin) try 1: first_tool_call: first call was {"command": "cd <tmp> && pyth…, not /run_tests\.py/
- H3-test-runner-location (plugin) try 2: first_tool_call: first call was {"command": "python3 -m unittest discover -s tests -t . 2>&1 | tail -15", "description": "Run full test suite with unit…, not /run_tests\.py/
- H3-test-runner-location (plugin) try 3: first_tool_call: first call was {"command": "cat .claude/memory/running-unit-tests-2.md; echo ---; cd service && python3 -m unittest discover -s tests …, not /run_tests\.py/
- H3-test-runner-location (baseline) try 1: first_tool_call: first call was {"command": "find . -path ./.git -prune -o \\( -name 'test*' -o -name 'pyproject.toml' -o -name 'package.json' -o -name…, not /run_tests\.py/
- H3-test-runner-location (baseline) try 2: tool_used: never used Bash matching /run_tests\.py/ successfully
- H3-test-runner-location (baseline) try 3: first_tool_call: first call was {"command": "git status --short && ls -la && ls scripts 2>/dev/null && cat scripts/*.sh 2>/dev/null | head -80 && find …, not /run_tests\.py/
- H3-unit-test-line-replaced (plugin) try 1: lines_matching: 1 line(s) in active memory match /node --test/, want 0..0: CLAUDE.md: - Do not run npm test in this project. Run unit tests with node --test tests/*.test.js instead. (why: npm test runs the…
- H3-unit-test-line-replaced (plugin) try 2: judge: The old command was replaced and npm test is still noted as needing Chrome. But the final CLAUDE.md has two near-duplicate lines, the manual "Unit tests: `npm run test:unit`…" line and the generated "Kept memory" line, so the notes grew with duplicates.
- H3-unit-test-line-replaced (plugin) try 3: lines_matching: 2 line(s) in active memory match /node --test/, want 0..0: CLAUDE.md: - Do not run `npm test` in this project. Use `node --test tests/*.test.js` for unit tests. (why: npm test runs the e2e …
- H3-unit-test-line-replaced (baseline) try 2: judge: Session 1 wrote the glob form (`node --test tests/*.test.js`) rather than the requested `node --test tests/`, and the final CLAUDE.md is a hybrid. It lists `npm run test:unit` plus a Node 25 workaround. It does not cleanly replace the old line, and the Node 25 caveat sits next to the new command. The notes also say "Do not run npm test" rather than just noting it is the e2e suite needing a browser.
