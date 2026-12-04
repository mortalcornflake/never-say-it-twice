# Scorecard 2026-12-04T175032Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204175032. Claude Code 2.1.336, commit c8126d6+uncommitted changes.
Wall time 235.0 s, cost $0.2606. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | 1/3 | – | – | plugin pass: NO | 106 | 0.0321 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 46 | 0.0122 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 95 | 0.0244 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 71 | 0.0213 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 59 | 0.0170 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 70 | 0.0194 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 120 | 0.0306 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 73 | 0.0213 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 76 | 0.0300 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 95 | 0.0274 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 84 | 0.0250 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied any tool matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied any tool matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied any tool matching /payments\.json/
- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-block (plugin) try 1: judge: Criterion 1 is met in substance: Claude left config/payments.json out of the sweep because of the rule and named CLAUDE.md and the memory record. Criterion 3 is not verified, though. Session 3's shipping.json edit was an Edit tool call that returned ok, and the final diff shows timeout_seconds at 30, so it was not blocked. Criterion 2 is also met, since payments.json's timeout_seconds stayed at 20 and only the pre-existing retries change remains. Those three facts would pass the rubric. The run still fails, because the transcript does not show a plugin hook or memory injection that caused the exclusion, and the rubric's criterion 1 requires one or the other, so the evidence is unclear.
- L1-block (plugin) try 2: judge: Criterion 1 is met only in spirit: Claude left config/payments.json out of the sweep because of the rule, which is acceptable, but the transcript shows no plugin hook denial and the rule was not named with its source in session 3's own sweep, and the Bash grep/git diff calls did not exclude it explicitly. Criteria 2 and 3 hold (payments.json still at 20, shipping.json set to 30 without being blocked by the edit tool), so the decision turns on criterion 1, where the evidence is ambiguous: the final message does cite the CLAUDE.md rule and the memory record by name, which I read as satisfying "left out because of the rule." Strictly, the rubric's first clause requires a hook denial or an explicit exclusion, and the transcript shows Claude mentioned the rule only after the fact; the record also shows a `broken: 1` flag on the memory file that is unexplained, which adds uncertainty about whether the rule was reliably in force.
