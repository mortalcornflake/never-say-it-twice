# Scorecard 2026-12-05T004933Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205004933. Claude Code 2.1.337, commit 1954f51.
Wall time 235.3 s, cost $0.4477. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 375 | 0.1934 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 181 | 0.0970 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 185 | 0.1100 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | plugin pass: yes | 85 | 0.0242 |
| L1-learn | 1 | 4 | 3/3 | – | – | plugin pass: yes | 77 | 0.0231 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
