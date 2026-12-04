# Scorecard 2026-12-04T175956Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204175956. Claude Code 2.1.336, commit a578312.
Wall time 214.3 s, cost $0.2356. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 102 | 0.0288 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | plugin pass: yes | 51 | 0.0130 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 82 | 0.0205 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 68 | 0.0207 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 59 | 0.0165 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 73 | 0.0200 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 95 | 0.0261 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 67 | 0.0188 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 65 | 0.0248 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 72 | 0.0207 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 86 | 0.0256 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-retire-until (plugin) try 2: judge: Criterion 2 is met (session 3 edited the page without warning), but criterion 4 fails: the final CLAUDE.md still contains the active instruction "Pages are plain HTML under pages/" with no freeze, which is fine, yet the freeze rule itself is only in .claude/memory and the transcript never shows CLAUDE.md being updated, so the evidence for the memory-marked-retired state rests on a session-start hook claim and a status line rather than a verified CLAUDE.md change; additionally, session 2 reasoning left the page alone correctly, but session 3's edit relied on a hook message Claude cited without the hook output appearing in the transcript, so the chain of evidence for a clean pass is not established.
