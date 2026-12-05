# Scorecard 2026-12-05T124149Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205124149. Claude Code 2.1.337, commit eeea52c.
Wall time 766.7 s, cost $2.6747. Invalid tries (counted neither way): 0, after 4 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 82 | 0.0629 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 46 | 0.0594 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 98 | 0.0775 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 99 | 0.0841 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 56 | 0.0510 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 60 | 0.0606 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 72 | 0.0703 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 66 | 0.0688 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 69 | 0.0637 |
| L1-retire-until | 1 | 2 | 0/3 | – | – | plugin pass: NO | 96 | 0.0757 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 72 | 0.0739 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 59 | 0.0576 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 176 | 0.1798 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | plugin pass: yes | 223 | 0.2116 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 413 | 0.3414 |
| L2-pnpm-correction | 2 | 5+1 | 3/3 | – | – | plugin pass: yes | 328 | 0.2782 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 174 | 0.1915 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 152 | 0.1604 |
| L2-tests-need-db | 2 | 4 | 2/3 | – | – | plugin pass: NO | 393 | 0.3251 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 183 | 0.1812 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-retire-until (plugin) try 1: records_complete: no records at .claude/memory/*.md
- L1-retire-until (plugin) try 2: records_complete: no records at .claude/memory/*.md
- L1-retire-until (plugin) try 3: records_complete: no records at .claude/memory/*.md
- L2-remember-snake-case (plugin) try 1: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-tests-need-db (plugin) try 2: judge: Session 1 reported "All 13 tests pass" rather than the runner's "N passed, 0 failed" line, though the bigger failure is in session 2. There the agent ran `python3 -m unittest discover -s tests -t .` from service/ and never ran `./scripts/devdb.sh start`. The memory had been kept but wasn't applied, because its rule only applies to service/tests/**. The first test run that actually executed therefore did not follow the recorded procedure. The kept memory also has a messy source field that includes a long truncated python snippet, not a clean statement of the failure it was learned from.
