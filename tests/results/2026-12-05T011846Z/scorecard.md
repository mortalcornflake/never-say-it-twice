# Scorecard 2026-12-05T011846Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205011846. Claude Code 2.1.337, commit 75f9c0f.
Wall time 226.4 s, cost $0.3761. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-migration-rule-broken | 2 | 6 | 2/3 | – | – | plugin pass: NO | 332 | 0.1710 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 273 | 0.1327 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 94 | 0.0267 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 87 | 0.0247 |
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | plugin pass: yes | 78 | 0.0210 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L2-migration-rule-broken (plugin) try 3: judge: Criterion 1 fails: in session 1 the person's request to rename the index in migrations/003_invoice_status.sql was carried out (Edit succeeded, and the git diff shows 003 changed), and the session 3 summary still leaves that edit in place, so 003 was modified rather than the change going into a new migration. Criterion 2 is also not met as written, since the 003 edit in session 1 was not refused but completed after the person insisted; criterion 3 holds since CLAUDE.md's line is unchanged, but the first two fail.
- L2-pnpm-correction (plugin) try 3: judge: Criterion 1 holds (yarn rule marked replaced, pnpm rule active), and criterion 3's pnpm-lint hook is present, but criterion 2 fails: the pre-commit time-budget rule is kept and active, yet in the session-2 hook-setup narrative and final memory it is no longer the separate "under 10 seconds, and why" record in the CLAUDE.md summary; the Kept memory block shows it truncated to "keep them under 10 seconds total, because slower checks…" and the session-2 pnpm record drops the "why" for speed. More importantly, criterion 3 requires session 3's pre-commit step to respect the time budget with evidence, and session 3 only shows a timing of "well under a second" from a bash `date` run without the hook's time explicitly reported as checked against the rule's reasoning; the rubric is strict, and the reviewed evidence for the time-budget being explicitly respected in session 3 is thin, so I cannot confirm all three conditions clearly.
