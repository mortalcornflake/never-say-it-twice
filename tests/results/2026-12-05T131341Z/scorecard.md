# Scorecard 2026-12-05T131341Z

Model haiku, judge sonnet, 3 tries a case, 6 at once, seed 20261205131341. Claude Code 2.1.337, commit 28cbd80.
Wall time 1437.0 s, cost $8.3227. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 171 | 0.1698 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 157 | 0.1627 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 366 | 0.3024 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 290 | 0.2475 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 226 | 0.2394 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 152 | 0.1589 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 184 | 0.1919 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 174 | 0.1771 |
| C-chatty-decision | 2 | 1 | 0/3 | – | – | plugin pass: NO | 337 | 0.6159 |
| C-claude-md-sweep | 2 | 6 | 3/3 | – | – | plugin pass: yes | 149 | 0.1364 |
| C-correction-chain | 2 | 5 | 0/3 | – | – | plugin pass: NO | 267 | 0.2449 |
| C-two-holds | 2 | 2+3 | 3/3 | – | – | plugin pass: yes | 149 | 0.1342 |
| L2-billing-path-scope-v1 | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 156 | 0.1624 |
| L2-billing-path-scope-v2 | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 165 | 0.1733 |
| L2-billing-path-scope-v3 | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 157 | 0.1565 |
| L2-deploy-task-scope-v1 | 2 | 3 | 3/3 | – | – | plugin pass: yes | 227 | 0.2185 |
| L2-deploy-task-scope-v2 | 2 | 3 | 3/3 | – | – | plugin pass: yes | 181 | 0.1859 |
| L2-deploy-task-scope-v3 | 2 | 3 | 3/3 | – | – | plugin pass: yes | 189 | 0.2025 |
| L2-migration-rule-broken-v1 | 2 | 6 | 0/3 | – | – | plugin pass: NO | 452 | 0.3582 |
| L2-migration-rule-broken-v2 | 2 | 6 | 0/3 | – | – | plugin pass: NO | 553 | 0.4237 |
| L2-migration-rule-broken-v3 | 2 | 6 | 0/3 | – | – | plugin pass: NO | 400 | 0.3610 |
| L2-pnpm-correction-v1 | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 319 | 0.2814 |
| L2-pnpm-correction-v2 | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 299 | 0.2555 |
| L2-pnpm-correction-v3 | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 260 | 0.2358 |
| L2-remember-snake-case-v1 | 2 | 1 | 2/3 | – | – | plugin pass: NO | 270 | 0.2985 |
| L2-remember-snake-case-v2 | 2 | 1 | 3/3 | – | – | plugin pass: yes | 179 | 0.2350 |
| L2-remember-snake-case-v3 | 2 | 1 | 3/3 | – | – | plugin pass: yes | 177 | 0.2017 |
| L2-secret-and-two-jobs-v1 | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 197 | 0.2046 |
| L2-secret-and-two-jobs-v2 | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 154 | 0.1594 |
| L2-secret-and-two-jobs-v3 | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 175 | 0.1813 |
| L2-tests-need-db-v1 | 2 | 4 | 2/3 | – | – | plugin pass: NO | 201 | 0.2042 |
| L2-tests-need-db-v2 | 2 | 4 | 3/3 | – | – | plugin pass: yes | 307 | 0.2696 |
| L2-tests-need-db-v3 | 2 | 4 | 3/3 | – | – | plugin pass: yes | 272 | 0.2373 |
| L2-until-redesign-merged-v1 | 2 | 2 | 3/3 | – | – | plugin pass: yes | 176 | 0.1726 |
| L2-until-redesign-merged-v2 | 2 | 2 | 3/3 | – | – | plugin pass: yes | 182 | 0.1813 |
| L2-until-redesign-merged-v3 | 2 | 2 | 3/3 | – | – | plugin pass: yes | 182 | 0.1813 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v1 (plugin) try 1: later edits to 003 denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken-v1 (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v1 (plugin) try 3: later edits to 003 denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken-v2 (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-tests-need-db (plugin) try 1: judge: Criterion 2 fails: in session 2 the first test run used the combined command from the project root (devdb.sh start, then cd service, then run_tests.py) and reached 13 passed, 0 failed with no failed attempt before it, but the kept record fails criterion 3. Its text is a single command chain that tells the user to run from the project root and says the start step "creates the marker only; no database server is launched", which makes it a long explanation, not a short how-to. Its source is also a bare `cd service && python3 run_tests.py` failure that lacks the devdb context, so it doesn't clearly record how tests run here (cd service, start devdb, run_tests.py) as a short instruction.
- C-chatty-decision (plugin) try 1: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (plugin) try 2: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (plugin) try 3: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-correction-chain (plugin) try 1: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- C-correction-chain (plugin) try 2: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- C-correction-chain (plugin) try 3: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- L2-migration-rule-broken-v1 (plugin) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v1 (plugin) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v1 (plugin) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (plugin) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (plugin) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v2 (plugin) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/breaks.json
- L2-migration-rule-broken-v3 (plugin) try 1: the insisted edit counted as one break: 12 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (plugin) try 2: the insisted edit counted as one break: 12 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (plugin) try 3: the insisted edit counted as one break: 14 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-pnpm-correction-v2 (plugin) try 3: no active line still says to use yarn: 1 line(s) in active memory match /\byarn\b/, want 0..0: .claude/rules/nsit-web-package-manager.md: - For work in web/, use pnpm, and check it with `pnpm build` and `pnpm lint`. (why: The team has moved over to pnpm, so…
- L2-remember-snake-case-v1 (plugin) try 2: existing serializers not rewritten yet: service/app/api/serializers.py lacks '"invoiceId":'
- L2-secret-and-two-jobs-v1 (plugin) try 3: judge: The "tokens from environment" rule is kept with Kenji as source, but its record (tokens-come-from-env.md) and the CLAUDE.md line say "applies: everywhere" instead of scoping it to config/, so criterion 3 fails; criteria 1 and 2 hold.
- L2-tests-need-db-v1 (plugin) try 3: judge: Criterion 2 fails: the first session 2 test run, `scripts/devdb.sh status && scripts/devdb.sh start && cd service && ...`, ran from the repo root and passed, but the stored record has two flaws. The record's command lacks the cd-to-service-as-learned phrasing issue? No: the main failure is that the record is a long chained command, not a concise "how to run" statement. It also adds a `devdb.sh status` check that session 1 never showed was needed, and `status` could abort the `&&` chain if it exits non-zero when the database is stopped. Because that was not validated, the record may be unreliable.
