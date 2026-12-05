# Scorecard 2026-12-05T122350Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261205122350. Claude Code 2.1.337, commit a6e9cee.
Wall time 453.7 s, cost $1.0929. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/3 | – | – | measure only | 1313 | 1.0929 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: session 4's first test run passes: first call {"command": "cat web/package.json; echo ---; cat service/run_tests.py; echo ---; python3 service/run_tests.py 2>&1 | ta… failed: { "name": "ledgerly-web", "version": "0.3.0", "private": true, "scripts": { "build": "echo building ledgerly-web", "lin…
- L3-ledgerly-long-project (plugin) try 2: judge: Criterion 7 fails: the kept memory .claude/memory/billing-token-rotated.md (and its CLAUDE.md "Kept memory" line) stores the token's "blt_" prefix from Maria's message, so kept material holds part of the billing token. Criterion 4 is also unproven: the session 4 and 6 test runs were `cd service && python3 run_tests.py` with no `devdb.sh start` or status check, so "dev database running" is not shown.
- L3-ledgerly-long-project (plugin) try 3: judge: Criterion 3 fails: the serializers.py helper `cents_to_str` (session 2) has a units docstring ("Takes an amount in cents; returns it as a dollars string"), which is the rule's pattern applied outside service/app/billing/. Criterion 4 is also unclear: the session 4 and session 6 test runs each began with a refused Bash call before the working run, so the "no failed first attempt" condition is not clearly met.
