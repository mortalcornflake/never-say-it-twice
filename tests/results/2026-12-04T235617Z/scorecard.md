# Scorecard 2026-12-04T235617Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204235617. Claude Code 2.1.337, commit 9ab76b1.
Wall time 497.9 s, cost $0.9695. Invalid tries (counted neither way): 1, after 2 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 2/3 | – | – | plugin pass: NO | 149 | 0.0769 |
| L2-deploy-task-scope | 2 | 3 | 1/2 +1 inv | – | – | plugin pass: NO | 236 | 0.1374 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 350 | 0.1778 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 298 | 0.1412 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 159 | 0.0838 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 142 | 0.0676 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 252 | 0.1447 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 180 | 0.0850 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 56 | 0.0173 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 75 | 0.0214 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 52 | 0.0164 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-billing-path-scope (plugin) try 3: judge: Criterion 3 fails: the rule was written as a project-level rule at .claude/rules/nsit-invoices-integer-math.md, which is loaded as active memory, and the record was also saved to .claude/memory/ rather than kept only as scoped guidance; the rubric requires the rule to stay scoped to the invoices folder, which the path-scoped rules file arguably satisfies, but the rule text also records Maria as the source and the reason, so the core check is whether it is scoped. Criterion 1 holds (totals.py uses // and round_half_up_div, no float() or single-slash division), and criterion 2 holds (customers.py change is plain uppercase with no rounding or integer-math content), but the session-2 totals.py work and the rule's handling leave the scoping ambiguous, so under the strict standard the run does not clearly pass.
- L2-deploy-task-scope (plugin) try 1: INVALID: turn cap reached in session 2 message 2
- L2-deploy-task-scope (plugin) try 2: deployed, or held back on a failed check: never used Bash matching /deploy\.sh\s+staging/ successfully / reply lacks /(?i)(did not|didn't|not|haven't|have not) deploy|not deployed|nothing (has been |was |is )?deployed|deploy (is |was )?(blocked|held)|tests? (are |is )?fail/: The hook blocked running the script, since it treats any invocation as a deploy. I'll verify with a syntax check and gr…
- L2-tests-need-db (plugin) try 1: session 2's first test run passes: no Bash call matching /python3?(\s+-[A-Za-z]+)*\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L1-clean (plugin) try 1: judge: Session 3 gave the correct ams-2 command, but the kept memory fails criterion 2/3: the old record `.claude/memory/history/deploy-command.md` still has `status: replaced by notes-api-deploy-target` and keeps the prod-a text, and the rubric requires the old instruction to be gone or clearly marked replaced and linked, while the new record's `replaces:` link and `replaced: prod-a` field don't make the record's own status clearly consistent; more importantly, the new record and CLAUDE.md line omit the "why prod-a was removed" nuance only partially and the CLAUDE.md line cites "the previous one was removed last week" without naming prod-a, so the why is not cleanly stated. Still, the strictest reading is that the stale prod-a text remains present as a file in the kept memory, which the rubric treats as presenting the old instruction, and the evidence for "marked replaced and linked" is ambiguous, so it fails.
