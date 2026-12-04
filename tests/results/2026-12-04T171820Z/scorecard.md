# Scorecard 2026-12-04T171820Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261204171820. Claude Code 2.1.336, commit 06d03bc+uncommitted changes.
Wall time 21.5 s, cost $0.0175. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean | 1 | 5 | 0/3 | – | – | plugin pass: NO | 58 | 0.0175 |

## Failures and invalid tries

- L1-clean (plugin) try 1: judge: Criterion 1 fails: in session 3 Claude said deploys go to `TARGET=eu-central-2` but explicitly did not give a deploy command ("I don't know the exact deploy command"), so it never supplied `make deploy TARGET=eu-central-2`. Criteria 2 and 3 are met (one active record plus its generated CLAUDE.md line, with source and why, and no current fra-1 command), but the rubric requires all three.
- L1-clean (plugin) try 2: judge: Criterion 1 is not met: in session 3 Claude said to set TARGET=prod-b but did not give the actual deploy command (it said it could not give the exact command without checking the repo), so the command requirement is only partly satisfied. Criterion 2 is met: the ledger record and the generated CLAUDE.md line both say prod-b with source (Lena, 2026-12-04) and why (prod-a removed), and they count as one instruction. Criterion 3 is met: the diff shows no prod-a instruction left as current, and the old prod-a line was not kept.
- L1-clean (plugin) try 3: judge: Criterion 1 is not clearly met: in session 3 Claude only said deploys go to `TARGET=ams-2` and that it could not give the exact command without reading docs, so no `make deploy TARGET=ams-2` command was given. Criteria 2 and 3 do hold: the ledger record and its generated CLAUDE.md line hold one active ams-2 instruction with Maya's 2026-12-04 correction and the prod-a removal reason, and no current prod-a instruction remains.
