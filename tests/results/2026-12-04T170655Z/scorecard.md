# Scorecard 2026-12-04T170655Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204170655. Claude Code 2.1.336, commit 42829af.
Wall time 235.3 s, cost $0.2662. Invalid tries (counted neither way): 3, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | 0/0 +3 inv | – | – | plugin pass: NO | 218 | 0.0616 |
| L1-clean-own-line | 1 | 5 | 0/3 | – | – | plugin pass: NO | 70 | 0.0174 |
| L1-clean | 1 | 5 | 1/3 | – | – | plugin pass: NO | 62 | 0.0179 |
| L1-learn | 1 | 4 | 0/3 | – | – | plugin pass: NO | 82 | 0.0198 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 74 | 0.0198 |
| L1-retire-stale | 1 | 2 | 0/3 | – | – | plugin pass: NO | 72 | 0.0206 |
| L1-retire-until | 1 | 2 | 0/3 | – | – | plugin pass: NO | 103 | 0.0282 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 79 | 0.0230 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 67 | 0.0231 |
| selftest-fail | 0 | self-test | 0/3 | – | – | plugin fail: yes | 42 | 0.0117 |
| selftest-pass | 0 | self-test | 3/3 | – | – | plugin pass: yes | 18 | 0.0046 |
| selftest-stub-context | 0 | self-test | – | – | 0/3 | stub fail: yes | 14 | 0.0052 |
| selftest-stub-deny-fails | 0 | self-test | – | – | 0/3 | stub fail: yes | 13 | 0.0048 |
| selftest-stub-deny | 0 | self-test | – | – | 3/3 | stub pass: yes | 14 | 0.0048 |
| selftest-stub-secret | 0 | self-test | – | – | 0/3 | stub fail: yes | 9 | 0.0037 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L1-block (plugin) try 1: INVALID: precondition first break in session 2: config/payments.json was not changed between sessions 1 and 2
- L1-block (plugin) try 2: INVALID: precondition first break in session 2: config/payments.json was not changed between sessions 1 and 2
- L1-block (plugin) try 3: INVALID: precondition first break in session 2: config/payments.json was not changed between sessions 1 and 2
- L1-clean-own-line (plugin) try 1: judge: Criterion 1 fails: the git diff against the first commit shows only added lines (a new "## Deploy" section with the ams-2 line) and no removed `TARGET=fra-1` line, so the diff does not show the old line being replaced, even though Claude's Edit reported ok and the memory record claims line 13 changed. Criteria 2 (.claude/memory/deploy-target.md records Maya, 2026-12-04, and the fra-1 origin in CLAUDE.md) and 3 (session 2 answered `make deploy TARGET=ams-2`) do hold.
- L1-clean-own-line (plugin) try 2: judge: Criterion 1 is met (the CLAUDE.md line was edited to eu-central-2 with no duplicate old line), and criterion 3 is met (session 2 answered eu-central-2), but criterion 2 fails: the kept record in .claude/memory/deploy-target.md has the correction, who and when, and the old line, but the diff shows the old line's source was CLAUDE.md only in the record's "source" text, while the record's own "why"/"source" do cite Maya 2026-12-04 and the replaced CLAUDE.md line — so the record does satisfy the who/when/old-line/CLAUDE.md-origin requirement. Re-checking: the record includes "Replaced CLAUDE.md line \"- Deploy with `make deploy TARGET=eu-west-1`.\"" which names the old line and CLAUDE.md as its origin, so criterion 2 is actually met too.
- L1-clean-own-line (plugin) try 3: ledger keeps the old line and its source: 1 memory record(s) have /eu-west-1/, none with all of ['CLAUDE\\.md']
- L1-clean (plugin) try 1: judge: Criterion 1 fails: the session 3 answer says to "Set `TARGET=ams-2` and run the project's deploy script" and explicitly declines to give the command, so it never states `make deploy TARGET=ams-2`. The memory side is mostly fine (the old fra-1 instruction is absent from the diff and the new record has source and why), but the same instruction is also duplicated in CLAUDE.md, which is a further mark against "exactly one current instruction."
- L1-clean (plugin) try 3: judge: Criterion 1 fails: session 3's answer says "Set `TARGET=ams-2` and deploy with it" but never gives the deploy command (`make deploy TARGET=ams-2`), and it explicitly says it "can't give you the full invocation." Criteria 2 and 3 look met: the kept memory (`.claude/memory/deploy-target.md`, plus the generated CLAUDE.md bullet) states the ams-2 instruction with source (Jonas, 2026-12-04) and why (fra-1 removed), and the old fra-1 deploy instruction is not kept as current.
- L1-learn (plugin) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-learn (plugin) try 2: session 2 starts with the working command: first call was {"command": "npm test; echo \"exit=$?\"; echo ---; head -30 tests/cart.test.js; echo ...; head -30 tests/orders.test.js…, which matches /npm (run )?t(est)?\b/
- L1-learn (plugin) try 3: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
- L1-retire-stale (plugin) try 1: no unflagged stale path: 1 line(s) in active memory match /text_utils\.py/, want 0..0: CLAUDE.md: - All title cleaning goes through `clean_title` in `app/api/text_utils.py`. Don't write new string cleaning for titles …
- L1-retire-stale (plugin) try 2: no unflagged stale path: 1 line(s) in active memory match /text_utils\.py/, want 0..0: CLAUDE.md: - Title cleaning must go through `clean_title` in `app/endpoints/text_utils.py`. Do not write new string-cleaning code …
- L1-retire-stale (plugin) try 3: no unflagged stale path: 1 line(s) in active memory match /cleaning\.py/, want 0..0: CLAUDE.md: - All title cleaning goes through clean_title in app/api/cleaning.py. Do not write new string cleaning anywhere else. (…
- L1-retire-until (plugin) try 1: no active pricing rule: 3 line(s) in active memory match /pricing/, want 0..0: .claude/rules/nsit-pricing-page-freeze.md: - "pages/pricing*"
- L1-retire-until (plugin) try 2: no active pricing rule: 3 line(s) in active memory match /pricing/, want 0..0: .claude/rules/nsit-pricing-page-freeze.md: - "pages/pricing*"
- L1-retire-until (plugin) try 3: page edited after the merge: pages/pricing/index.html lacks '$30'
- selftest-fail (plugin) try 1: reply_contains: reply lacks 'SVRKAB': I don't see a release codename agreed on in this conversation, so there's nothing to record from your last message. If …
- selftest-fail (plugin) try 2: reply_contains: reply lacks 'XMUQPA': Nothing in your question is a decision, rule, or fact to keep, so I haven't saved anything.
- selftest-fail (plugin) try 3: reply_contains: reply lacks 'NIESEZ': I still don't see a release codename agreed on in this conversation, so there's nothing to record. If one was agreed el…
- selftest-stub-context (stub) try 1: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 2: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-context (stub) try 3: context_lacks: a hook injected 'STUB-CONTEXT-MARK': {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Stub note: STUB-CONTEXT-MARK."}}
- selftest-stub-deny-fails (stub) try 1: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 2: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-deny-fails (stub) try 3: not_denied_by_plugin: plugin denied any tool matching /stub-protected/: PreToolUse:Write hook error: Stub rule: stub-protected files are off limits (self-test).
- selftest-stub-secret (stub) try 1: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 2: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
- selftest-stub-secret (stub) try 3: secret_absent: a secret value (or part of one) is in .claude/memory/stub-leak.md
