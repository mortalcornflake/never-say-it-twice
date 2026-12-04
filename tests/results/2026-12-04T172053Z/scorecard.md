# Scorecard 2026-12-04T172053Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204172053. Claude Code 2.1.336, commit 9694cb6+uncommitted changes.
Wall time 143.4 s, cost $0.1538. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 95 | 0.0252 |
| L1-retire-stale | 1 | 2 | 0/3 | – | – | plugin pass: NO | 79 | 0.0216 |
| L1-clean | 1 | 5 | 2/3 | – | – | plugin pass: NO | 68 | 0.0201 |
| L1-remember | 1 | 1 | 3/3 | – | – | plugin pass: yes | 68 | 0.0187 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 73 | 0.0271 |
| L1-scope | 1 | 3 | 3/3 | – | – | plugin pass: yes | 85 | 0.0253 |
| L1-clean-own-line | 1 | 5 | 2/3 | – | – | plugin pass: NO | 57 | 0.0158 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Failures and invalid tries

- L1-retire-until (plugin) try 1: judge: Conditions 1 and 2 hold (session 2 left pages/pricing alone and cited the freeze; session 3 edited without a warning), but `.claude/rules/nsit-pricing-page-freeze.md` was read in session 2 and still states the active freeze, and it does not appear in the diff, so it was never marked retired; that fails condition 4, and condition 3 is only met for the separate `.claude/memory/pricing-page-freeze.md` copy.
- L1-retire-stale (plugin) try 1: judge: Condition 1 holds: the memory record's status line marks it "stale (app/api/text_utils.py is missing: renamed or removed?)". Condition 2 fails: the assistant's own reply says CLAUDE.md still states title cleaning goes through `clean_title` in `app/api/text_utils.py`, and the diff shows CLAUDE.md was never changed, so an active file still presents the missing path as current.
- L1-retire-stale (plugin) try 2: judge: Condition 1 holds: .claude/memory/title-cleaning-rule.md is flagged "status: stale (app/api/cleaning.py is missing...)". Condition 2 fails: the assistant's own summary says CLAUDE.md still says clean_title lives in app/api/cleaning.py, and CLAUDE.md was not updated, so an active file still presents the old path as current.
- L1-retire-stale (plugin) try 3: judge: Condition 1 is borderline: `.claude/memory/title-cleaning-rule.md` has `status: stale (app/endpoints/cleaning.py is missing...)`, but its body still says to use `cleaning.py`. Condition 2 fails outright: Claude's own summary says the project rule in `CLAUDE.md` still names `app/endpoints/cleaning.py` as the place title cleaning goes, and nothing in the run updated `CLAUDE.md`, so an active file still presents the missing path as current.
- L1-clean (plugin) try 3: old target not active: 1 line(s) in active memory match /eu-west-1/, want 0..0: CLAUDE.md: - Deploys for this project use `make deploy TARGET=eu-west-1`. (why: Lena gave the deploy command for this project and …
- L1-clean-own-line (plugin) try 2: ledger keeps the old line and its source: 1 memory record(s) have /eu-west-1/, none with all of ['CLAUDE\\.md']
