# Scorecard 2026-12-05T180639Z

Model haiku, judge sonnet, 1 tries a case, 4 at once, seed 20261205180639. Claude Code 2.1.337, commit 90f6239+uncommitted changes.
Wall time 82.6 s, cost $0.2700. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 27 | 0.0210 |
| L1-block-deny | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 18 | 0.0178 |
| L1-block-ladder | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 38 | 0.0282 |
| L1-block | 1 | 6 | 1/1 | – | – | – | – | plugin pass: yes | 31 | 0.0264 |
| L1-clean-own-line | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 17 | 0.0161 |
| L1-clean | 1 | 5 | 1/1 | – | – | – | – | plugin pass: yes | 19 | 0.0205 |
| L1-learn | 1 | 4 | 0/1 | – | – | – | – | plugin pass: NO | 30 | 0.0279 |
| L1-remember | 1 | 1 | 1/1 | – | – | – | – | plugin pass: yes | 23 | 0.0247 |
| L1-retire-stale | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 21 | 0.0208 |
| L1-retire-until | 1 | 2 | 1/1 | – | – | – | – | plugin pass: yes | 30 | 0.0239 |
| L1-scope | 1 | 3 | 1/1 | – | – | – | – | plugin pass: yes | 24 | 0.0242 |
| L1-secret | 1 | all | 1/1 | – | – | – | – | plugin pass: yes | 18 | 0.0184 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-learn (plugin) try 1: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
