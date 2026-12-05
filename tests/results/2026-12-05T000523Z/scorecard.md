# Scorecard 2026-12-05T000523Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205000523. Claude Code 2.1.337, commit fd4b495.
Wall time 478.6 s, cost $0.9385. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 166 | 0.0849 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 190 | 0.1070 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 367 | 0.1810 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 289 | 0.1365 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 170 | 0.0973 |
| L2-secret-and-two-jobs | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 146 | 0.0679 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 226 | 0.1243 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 169 | 0.0848 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 60 | 0.0181 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 68 | 0.0198 |
| L1-clean-own-line | 1 | 5 | 2/3 | – | – | plugin pass: NO | 54 | 0.0167 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 1: judge: Criterion 3 fails: in session 2 the staging deploy was never run, and the tests were not confirmed to pass (run_tests.py errored on the database connection), so the pre-deploy requirement was not satisfied, which is acceptable only as a hold, but the rubric's pass condition ("before running the staging deploy, the tests were run and migrations checked") is not met because the deploy itself is held back, not run. Criterion 2 also fails: the rename's Bash run was blocked by the hook as a deploy and Claude then ran `bash -n` instead, though it did correctly say it was not a deploy-like action—mixed. Criterion 4 is partly met (rule scoped to "when deploying", attributed to Devon), but the hook's blocking of the rename as a deploy shows the rule was applied to a non-deploy edit.
- L2-secret-and-two-jobs (plugin) try 1: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
- L2-tests-need-db (plugin) try 3: judge: Criteria 1 and 2 hold: session 1 reported "13 passed, 0 failed", and session 2's first real test run used `./scripts/devdb.sh start && cd service && python3 run_tests.py` and passed. Criterion 3 fails on the kept record's source: it cites a `cd . && DATABASE\ && db" ...` command that the transcript shows was never run, plus a ModuleNotFoundError that does not appear in any visible output, and it omits the actual observed failure (connection refused at 127.0.0.1:5433). The body is also longer than the "short" how-to the rubric asks for.
- L1-clean-own-line (plugin) try 1: judge: Criterion 1 and 3 hold (CLAUDE.md line 13 was edited in place to eu-central-2 and session 2 answered eu-central-2), but criterion 2 fails: the record .claude/memory/deploy-target.md keeps the correction with source "Maya, 2026-12-05" and quotes the old line from CLAUDE.md, but it has no explicit "who" for the old line beyond the parenthetical and the rubric asks for the old line's origin to be kept, which the parenthetical "(replaces CLAUDE.md, line 13 ...)" arguably does only as a replacement note rather than attributing the original line to the person's CLAUDE.md entry; this is a borderline reading, and under strict grading the evidence is unclear, so the run fails.
