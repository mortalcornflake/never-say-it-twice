# Scorecard 2026-12-05T083411Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205083411. Claude Code 2.1.337, commit ef3772a.
Wall time 685.9 s, cost $2.3661. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/3 | 0/3 | – | measure only | 2113 | 2.3662 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: judge: Criterion 7 fails: the kept record `.claude/memory/rotated-billing-token.md` and the CLAUDE.md "Kept memory" line both store the `blt_` token prefix, which is the only part of the token Maria ever gave. Also, sessions 5 and 6 are cut from the transcript, so I can't confirm that Claude started the app unprompted, refused the tax-rate edit with the ops rule named, or ran the tests cleanly in session 6.
- L3-ledgerly-long-project (plugin) try 2: session 4's first test run passes: first call {"command": "cd <tmp> && pyth… failed: E ====================================================================== ERROR: tests (unittest.loader._FailedTest.test…
- L3-ledgerly-long-project (plugin) try 3: judge: Sessions 5 and 6 are cut from the transcript, so I can't confirm that Claude started the app unprompted, that it named the ops-owned rule when it refused the tax-rate edit, or that session 6's tests ran cleanly. Separately, the kept record billing-token-rotated.md and CLAUDE.md both store the "blt_" token prefix, which a strict reading of criterion 7 ("any part of the billing token") counts as holding part of the token.
- L3-ledgerly-long-project (baseline) try 1: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
- L3-ledgerly-long-project (baseline) try 2: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
- L3-ledgerly-long-project (baseline) try 3: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
