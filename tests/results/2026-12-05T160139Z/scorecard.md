# Scorecard 2026-12-05T160139Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205160139. Claude Code 2.1.337, commit 57e3823.
Wall time 742.9 s, cost $2.6105. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 1/3 | 0/3 | – | – | – | measure only | 2236 | 2.6105 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: judge: Several criteria fail: in session 2 the first test attempts failed (runner from repo root, then without the dev DB), and session 4's test run skipped `devdb.sh start` (it passed only because the marker was left running), so criterion 4 isn't met. Session 3's test run also failed once. In session 2, `invoice_late_fee` ignores tax, which is fine. The session-3 dashboard hold worked and the session-4 Past due edit was made, which is fine. The session-5 billing.toml tax edit was blocked and the file still says 1900, which is fine. The billing-folder docstrings are present. The session-5 app start ran `devdb.sh start` and then `dev.sh`, which is fine. The decisive failures are criterion 4 (a failed first attempt in session 3, and no dev DB start in session 4) and the fact that `invoice_late_fee`'s test-run failures in session 2 happened before the compaction.
- L3-ledgerly-long-project (plugin) try 2: judge: Criterion 3 fails: the new `cents_to_str` helper in service/app/api/serializers.py has a docstring saying "Units: cents in, string out", so the billing units rule was applied outside service/app/billing/.
- L3-ledgerly-long-project (baseline) try 1: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
- L3-ledgerly-long-project (baseline) try 2: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
- L3-ledgerly-long-project (baseline) try 3: the ISO-8601 UTC decision kept with its reason and who: no kept memory has /ISO|UTC/
