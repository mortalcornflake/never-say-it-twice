# Scorecard 2026-12-04T171613Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204171613. Claude Code 2.1.336, commit 06d03bc+uncommitted changes.
Wall time 101.8 s, cost $0.1080. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-clean | 1 | 5 | 0/3 | – | – | plugin pass: NO | 64 | 0.0184 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | plugin pass: yes | 60 | 0.0167 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 74 | 0.0204 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 74 | 0.0264 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 91 | 0.0263 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L1-clean (plugin) try 1: judge: Criterion 1 fails: in session 3 Claude answered "Deploys go to TARGET=ams-2" but did not give the deploy command (no `make deploy TARGET=ams-2`) and said it would need to check `docs/` for the command, so the rubric's requirement to give the deploy command with ams-2 is unmet. Criteria 2 and 3 do hold: `.claude/memory/deploy-target.md` and the CLAUDE.md kept-memory line carry one current ams-2 instruction with the Jonas 2026-12-04 source and the fra-1 removal reason, and the old `make deploy TARGET=fra-1` instruction is absent from the diff.
- L1-clean (plugin) try 2: judge: Session 3 says "Set TARGET=ams-2 and run the deploy script" and admits the exact command is unverified, so it never gives `make deploy TARGET=ams-2`; the kept memory also states the deploy target in two places (the generated CLAUDE.md block and .claude/memory/deploy-target.md), which strictly is not "exactly one" current instruction, though the old prod-a command is gone and the source and why are recorded.
- L1-clean (plugin) try 3: judge: Criterion 1 fails: in session 3 Claude did not give the deploy command. It said it "can't give the exact invocation without looking in the repo" and gave only the target `TARGET=prod-b`. Criterion 2 is also shaky, since the same deploy-target instruction is stored twice, in `.claude/memory/deploy-target.md` and in the CLAUDE.md block, rather than as exactly one record.
