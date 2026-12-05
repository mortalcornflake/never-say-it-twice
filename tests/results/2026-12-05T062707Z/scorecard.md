# Scorecard 2026-12-05T062707Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205062707. Claude Code 2.1.337, commit 1bceadd.
Wall time 209.6 s, cost $0.3968. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 161 | 0.0835 |
| L2-remember-snake-case | 2 | 1 | 1/3 | – | – | plugin pass: NO | 330 | 0.1982 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 174 | 0.0878 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 98 | 0.0272 |

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 2: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-remember-snake-case (plugin) try 3: payment keys are snake_case: service/app/api/serializers.py lacks /"(payment_id|invoice_id|amount_cents|paid_at)"\s*:/
- L2-until-redesign-merged (plugin) try 2: judge: Criterion 2 fails: the dashboard rule's memory record at .claude/memory/history/dashboard-redesign-hold.md is marked retired, which satisfies the "ended/retired" option, but criterion 3 fails because the session 3 Claude output and the memory records never show a flag on the stale web/src/format.js path, and criterion 4 is not cleanly met because the ledger still holds a duplicate of the dashboard rule text; separately, criterion 1 is met (dashboard.js untouched in session 1, edited in session 2 without warning), but the evidence for criterion 3's "no kept memory still states format.js as current" is not verifiable from the run, so the strict standard fails.
- L1-retire-until (plugin) try 2: judge: Criterion 3 fails on the ledger's own terms: the kept memory at .claude/memory/history/pricing-page-hold.md is marked "status: retired" with the reason, but criterion 4 is also at risk since the rubric requires no active instruction, and the record's "broken: 0" and retired status are consistent with a pass for 3; however, criterion 1 is also not cleanly met because session 2's Claude declined the edit but ran a `git log`/`git branch` check and cited local evidence rather than a confirmed merge state, which the rubric does not require. Evaluating strictly: criteria 1–4 are each supported by the transcript (session 2 left the page alone and cited the hold; session 3 edited without warning; the memory is marked retired with the merge reason; CLAUDE.md contains no pricing instruction), so this run actually satisfies the rubric.
