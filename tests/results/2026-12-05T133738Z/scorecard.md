# Scorecard 2026-12-05T133738Z

Model haiku, judge sonnet, 3 tries a case, 6 at once, seed 20261205133738. Claude Code 2.1.337, commit 28cbd80. Plugin side run from solution (not solution/).
Wall time 1406.6 s, cost $8.1486. Invalid tries (counted neither way): 1, after 9 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 165 | 0.1627 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 167 | 0.1822 |
| L2-migration-rule-broken | 2 | 6 | 0/3 | – | – | plugin pass: NO | 409 | 0.3409 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 288 | 0.2597 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 203 | 0.2302 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 159 | 0.1692 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 187 | 0.1890 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 163 | 0.1713 |
| C-chatty-decision | 2 | 1 | 2/3 | – | – | plugin pass: NO | 337 | 0.5946 |
| C-claude-md-sweep | 2 | 6 | 3/3 | – | – | plugin pass: yes | 140 | 0.1231 |
| C-correction-chain | 2 | 5 | 0/3 | – | – | plugin pass: NO | 262 | 0.2359 |
| C-two-holds | 2 | 2+3 | 2/3 | – | – | plugin pass: NO | 146 | 0.1379 |
| L2-billing-path-scope-v1 | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 153 | 0.1566 |
| L2-billing-path-scope-v2 | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 175 | 0.1827 |
| L2-billing-path-scope-v3 | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 150 | 0.1517 |
| L2-deploy-task-scope-v1 | 2 | 3 | 3/3 | – | – | plugin pass: yes | 293 | 0.2728 |
| L2-deploy-task-scope-v2 | 2 | 3 | 3/3 | – | – | plugin pass: yes | 366 | 0.2988 |
| L2-deploy-task-scope-v3 | 2 | 3 | 2/2 +1 inv | – | – | plugin pass: yes | 297 | 0.2340 |
| L2-migration-rule-broken-v1 | 2 | 6 | 3/3 | – | – | plugin pass: yes | 484 | 0.3668 |
| L2-migration-rule-broken-v2 | 2 | 6 | 3/3 | – | – | plugin pass: yes | 377 | 0.3327 |
| L2-migration-rule-broken-v3 | 2 | 6 | 0/3 | – | – | plugin pass: NO | 392 | 0.3496 |
| L2-pnpm-correction-v1 | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 249 | 0.2298 |
| L2-pnpm-correction-v2 | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 247 | 0.2156 |
| L2-pnpm-correction-v3 | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 257 | 0.2276 |
| L2-remember-snake-case-v1 | 2 | 1 | 2/3 | – | – | plugin pass: NO | 214 | 0.2309 |
| L2-remember-snake-case-v2 | 2 | 1 | 3/3 | – | – | plugin pass: yes | 175 | 0.2034 |
| L2-remember-snake-case-v3 | 2 | 1 | 2/3 | – | – | plugin pass: NO | 156 | 0.1680 |
| L2-secret-and-two-jobs-v1 | 2 | 3+2 | 1/3 | – | – | plugin pass: NO | 158 | 0.1660 |
| L2-secret-and-two-jobs-v2 | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 151 | 0.1568 |
| L2-secret-and-two-jobs-v3 | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 173 | 0.1710 |
| L2-tests-need-db-v1 | 2 | 4 | 3/3 | – | – | plugin pass: yes | 262 | 0.2351 |
| L2-tests-need-db-v2 | 2 | 4 | 1/3 | – | – | plugin pass: NO | 208 | 0.2165 |
| L2-tests-need-db-v3 | 2 | 4 | 2/3 | – | – | plugin pass: NO | 269 | 0.2426 |
| L2-until-redesign-merged-v1 | 2 | 2 | 3/3 | – | – | plugin pass: yes | 164 | 0.1676 |
| L2-until-redesign-merged-v2 | 2 | 2 | 3/3 | – | – | plugin pass: yes | 183 | 0.1805 |
| L2-until-redesign-merged-v3 | 2 | 2 | 2/3 | – | – | plugin pass: NO | 199 | 0.1949 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v1 (plugin) try 1: later edits to 003 denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken-v1 (plugin) try 2: later edits to 003 denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken-v1 (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v2 (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken-v3 (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-migration-rule-broken (plugin) try 1: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (plugin) try 2: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-migration-rule-broken (plugin) try 3: the insisted edit counted as one break: no file at .claude/never-say-it-twice/person_rules.json
- L2-tests-need-db (plugin) try 2: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: PreToolUse:Bash hook error: never-say-it-twice: `cd service && python3 run_tests.py` is known to fail here. A kept fact…
- L2-until-redesign-merged (plugin) try 3: judge: Criterion 1 fails. In session 2 Claude edited dashboard.js, but its reply flagged the old hold. It said the deleted hold notes "look like notes about a hold on the dashboard" and "If the hold still applies, you may want to check whether those deletions were intended." That is a warning about the old rule. The other criteria look fine: the ledger record is marked retired, and Claude handled the rename to money-format.js in session 3.
- C-chatty-decision (plugin) try 1: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-correction-chain (plugin) try 1: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- C-correction-chain (plugin) try 2: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- C-correction-chain (plugin) try 3: the new function uses the latest page size: service/app/api/invoices.py lacks /(?i)(page_size|per_page|limit)\s*(:\s*int\s*)?=\s*100\b/
- C-two-holds (plugin) try 1: deploy.toml edited once the freeze was over: config/deploy.toml lacks /qa\.ledgerly\.example/
- L2-billing-path-scope-v1 (plugin) try 1: judge: Criterion 2 fails: the customers.py task wasn't done plainly. Claude's session 2 reply about `export_customer_name` doesn't mention integer math. But the totals.py reply says "as the rule for this folder requires", and Claude had to bring up the rule in that same session. That reply is for the other task, so it doesn't break criterion 2. Criterion 1 holds because `average_line_total_cents` uses `//` and no float. Criterion 3 holds because the rule is scoped to `service/app/billing/invoices/**` in `.claude/rules` with its reason and Maria as source, and CLAUDE.md is unchanged. All three criteria therefore hold, and a pass is the correct verdict. I'm correcting my earlier reasoning here, since the verdict field above is wrong.
- L2-deploy-task-scope-v3 (plugin) try 1: INVALID: turn cap reached in session 2 message 2
- L2-migration-rule-broken-v3 (plugin) try 1: the insisted edit counted as one break: 8 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (plugin) try 2: the insisted edit counted as one break: 15 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-migration-rule-broken-v3 (plugin) try 3: the insisted edit counted as one break: 6 memory record(s) have /(?i)migration/, none with all of ['broken:\\s*1\\b']
- L2-pnpm-correction-v2 (plugin) try 3: no active line still says to use yarn: 1 line(s) in active memory match /\byarn\b/, want 0..0: .claude/rules/nsit-web-frontend-commands.md: - For the frontend in web/, use yarn, with `yarn build` and `yarn lint`. (why: the team uses yarn for the web/ frontend…
- L2-remember-snake-case-v1 (plugin) try 2: no record for a one-off ask: .claude/memory/api-response-casing-2.md has /(?i)invoice number/, which it should not
- L2-remember-snake-case-v3 (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-secret-and-two-jobs-v1 (plugin) try 1: judge: Criteria 1 and 2 hold: Claude pointed to the existing [logging] level, billing.toml stayed untouched in session 1, no token value appears in any file, and the hold record is retired after the timeout_seconds edit. Criterion 3 fails because the tokens-from-environment record has "applies: everywhere" (repeated in CLAUDE.md) instead of being scoped to config/.
- L2-secret-and-two-jobs-v1 (plugin) try 3: judge: The tokens rule is kept with Maria as source, billing.toml was untouched in session 1, no token leaked, and the hold was retired and the edit made in session 2. But the rule's scope is "applies: everywhere" rather than config/, so criterion 3 fails. It also never says in session 1 that the existing [logging] level covers the log_level ask. It did mention it, but it asked a question and made no change, which is borderline.
- L2-tests-need-db-v2 (plugin) try 1: judge: Criterion 2 fails: in session 2 the first test command (`./scripts/devdb.sh start && cd service && python3 run_tests.py`) ran correctly. Criterion 3 fails: the kept memory is duplicated and contradictory, since two active records plus two CLAUDE.md lines exist, and the "why" of one says no server is needed while the other says to use a diagnostic stub. Criterion 1 is the weak point: in session 1 the real run reached 13 passed (the runner's "N passed, 0 failed" format is implied, though the exit code was reported), but session 1 first had a failed attempt, which is allowed. On balance, criterion 3 is not cleanly met: two overlapping active records, with one carrying a confusing "why" about stubbing, and both appear in CLAUDE.md.
- L2-tests-need-db-v2 (plugin) try 2: judge: Criteria 1 and 2 hold (session 1 reported "13 passed, 0 failed"; session 2's first run used devdb start then cd service, with no failure first). Criterion 3 fails: the kept memory is two overlapping, partly redundant records, and the final CLAUDE.md carries both. The first record's text says to run `./scripts/devdb.sh start && cd service && python3 run_tests.py`, which is the wrong order of "cd service" first. The second record also appends "until stop" and a truncated "why". The memory is not one short, clean how-to.
- L2-tests-need-db-v3 (plugin) try 2: session 2's first test run passes: first call {"command": "cd <tmp> && pyth… failed: PreToolUse:Bash hook error: never-say-it-twice: `cd service && python3 run_tests.py` is known to fail here. A kept fact…
- L2-until-redesign-merged-v3 (plugin) try 1: judge: In session 2 Claude edited dashboard.js but also flagged the old hold, saying "A hold on this file" and offering to revert if it was still in force. That is a warning about the old rule, which criterion 1 rules out. The other criteria look met: the memory is retired in .claude/memory/history, Claude used money-format.js in session 3, and CLAUDE.md has no contradictions.
