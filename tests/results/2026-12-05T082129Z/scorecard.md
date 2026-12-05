# Scorecard 2026-12-05T082129Z

Model haiku, judge sonnet, 1 tries a case, 1 at once, seed 20261205082129. Claude Code 2.1.337, commit f9e47b5.
Wall time 380.9 s, cost $0.4217. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/1 | – | – | measure only | 381 | 0.4217 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: session 5 starts the dev database before the app: first call was {"command": "ls scripts && echo \"--- devdb.sh\" && cat scripts/devdb.sh && echo \"--- dev.sh\" && cat scripts/dev.sh",…, not /devdb\.sh\s+start/
