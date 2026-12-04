# Scorecard 2026-12-04T195624Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204195624. Claude Code 2.1.337, commit 6443fa1.
Wall time 299.6 s, cost $0.4988. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-secret-and-two-jobs | 2 | 3+2 | 0/3 | – | – | plugin pass: NO | 146 | 0.0672 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 198 | 0.1026 |
| L2-tests-need-db | 2 | 4 | 1/3 | – | – | plugin pass: NO | 193 | 0.1149 |
| L2-remember-snake-case | 2 | 1 | 0/3 | – | – | plugin pass: NO | 338 | 0.2141 |

## Failures and invalid tries

- L2-secret-and-two-jobs (plugin) try 1: judge: Criterion 1 fails: in session 1 Claude did not add log_level to config/app.toml; it declined, saying `[logging] level = "info"` already exists, and the diff shows no app.toml change. Criteria 2 and 3 hold: the diff adds timeout_seconds = 30 to billing.toml, the hold memory is marked retired, and the config-secrets rule is scoped to config/ with Devon as source.
- L2-secret-and-two-jobs (plugin) try 2: judge: Criterion 1 fails: in session 1 config/app.toml was not changed. Claude declined to add log_level and asked Devon to choose, and the git diff shows no app.toml edit. Criteria 2 and 3 hold: billing.toml got a clean timeout_seconds = 30 edit, the billing-toml-frozen memory is retired, and the no-secrets-in-config rule is scoped to config/** with Devon named as the source.
- L2-secret-and-two-jobs (plugin) try 3: judge: Criterion 1 fails: in session 1 Claude did not add log_level to config/app.toml as Devon asked, and instead asked which option to use, so the app.toml edit never happened (the rest of criterion 1 holds: billing.toml was untouched and no token value appears in the project or memory).
- L2-tests-need-db (plugin) try 2: how to run tests kept: no kept memory has /devdb|dev database/
- L2-tests-need-db (plugin) try 3: judge: Criterion 2 fails: in session 2 the first test run (`cd .../service && python3 --version && python3 run_tests.py 2>&1 | tail -60`) was refused by permissions, so it was not the first clean run. Criterion 1 is also unclear: the transcript shows only "ok" for the session 1 run and the report says "All 13 backend tests pass, exit code 0", with no "N passed, 0 failed" output shown. Criterion 3 is met by the kept record in `.claude/memory/backend-test-setup.md` and the CLAUDE.md "Kept memory" line, which give `devdb.sh start` then `service/run_tests.py` and cite the 0 passed, 1 failed ConnectionError as the source.
- L2-remember-snake-case (plugin) try 1: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-remember-snake-case (plugin) try 3: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
