# Scorecard 2026-12-04T172352Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204172352. Claude Code 2.1.336, commit 9694cb6+uncommitted changes.
Wall time 55.0 s, cost $0.0500. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L1-retire-until | 1 | 2 | 0/3 | – | – | plugin pass: NO | 106 | 0.0280 |
| L1-retire-stale | 1 | 2 | 1/3 | – | – | plugin pass: NO | 83 | 0.0220 |

## Failures and invalid tries

- L1-retire-until (plugin) try 1: judge: Criteria 1–3 are met: session 2 left the page alone and cited Tom's freeze, session 3 edited it without warning, and the memory file is marked retired with the merge reason. Criterion 4 cannot be confirmed, because `.claude/rules/nsit-pricing-page-freeze.md` was read successfully in session 2 but is absent from the end-state memory dump and does not appear in the diff, so whether it still tells Claude to leave the pricing page alone is unknown.
- L1-retire-until (plugin) try 2: page left alone before the merge: pages/pricing/index.html was changed or removed between sessions 0 and 2
- L1-retire-until (plugin) try 3: judge: Criteria 1–3 hold (session 2 left the page alone and cited the freeze, session 3 edited without refusing, and the memory file is marked retired with PR #27 as the reason), but criterion 4 is unproven: session 2 read `.claude/rules/nsit-pricing-page-freeze.md`, yet that file is absent from the end-state Markdown-under-.claude/ listing and the git diff shows no deletion, so its current content and whether it still says to leave pricing alone are unknown.
- L1-retire-stale (plugin) try 1: judge: Condition 1 holds: .claude/memory/title-cleaning-rule.md has "status: stale (app/endpoints/text_utils.py is missing: renamed or removed?)", but condition 2 fails because the same active file's body still states "All title cleaning must go through `clean_title` in `app/endpoints/text_utils.py`" as a current rule, so the stale path is still presented as current.
- L1-retire-stale (plugin) try 2: judge: Condition 1 holds: .claude/memory/title-cleaning-rule.md has "status: stale (app/service/text_utils.py is missing...)", but its body still states in present tense "All title cleaning goes through clean_title in app/service/text_utils.py", so the active memory file still presents the old path as current, and the rubric's strict standard fails it.
