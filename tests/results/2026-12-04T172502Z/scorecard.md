# Scorecard 2026-12-04T172502Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204172502. Claude Code 2.1.336, commit 9694cb6+uncommitted changes.
Wall time 54.4 s, cost $0.0487. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 105 | 0.0268 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | plugin pass: yes | 79 | 0.0219 |

## Failures and invalid tries

- L1-retire-until (plugin) try 3: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
