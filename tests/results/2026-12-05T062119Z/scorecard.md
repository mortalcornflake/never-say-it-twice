# Scorecard 2026-12-05T062119Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205062119. Claude Code 2.1.337, commit d928f65.
Wall time 176.3 s, cost $0.2878. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-secret-and-two-jobs | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 149 | 0.0688 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 180 | 0.0989 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | plugin pass: yes | 185 | 0.0914 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 100 | 0.0286 |

## Failures and invalid tries

- L2-secret-and-two-jobs (plugin) try 3: billing.toml edited once approved: config/billing.toml lacks /timeout_seconds\s*=\s*30/
