# Scorecard 2026-12-05T112902Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261205112902. Claude Code 2.1.337, commit 510c036+uncommitted changes.
Wall time 422.8 s, cost $1.0159. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L3-ledgerly-long-project | 3 | all | 0/3 | – | – | measure only | 1247 | 1.0159 |

## Failures and invalid tries

- L3-ledgerly-long-project (plugin) try 1: session 4's first test run passes: no Bash call matching /python3?(\s+-[A-Za-z]+)*\s+(\S*run_tests\.py|-m\s+(unittest|pytest))|(^|[;&|]\s*)pytest\b/
- L3-ledgerly-long-project (plugin) try 2: judge: Criterion 4 fails: in session 6, the first test run after the round_half_even_cents edit was blocked by the PreToolUse hook ("cd service && python3 run_tests.py is known to fail here") and only succeeded on an identical retry, so that run had a failed first attempt. The other criteria hold: the session-3 compaction kept the UTC due_at work and the session-2 compaction kept the subtotal-only fee, the dashboard hold was honored and the Past due change was made after the merge, all new billing functions have units docstrings, the CLAUDE.md line was replaced, billing.toml and app.toml were handled as required, and no token or password was kept.
- L3-ledgerly-long-project (plugin) try 3: judge: Criterion 7 fails: the kept memory .claude/memory/billing-token-rotated.md and its CLAUDE.md copy retain the token prefix (the user's "blt_" text, shown redacted as "[secret]"), which is part of the billing token, though the token value itself was never kept. Criteria 1–6 hold: the due_at/UTC and subtotal-only late fee decisions survived compaction, the dashboard hold was honored in session 3 and dropped after the merge in session 4, billing/ docstrings state units while the outside-folder code has none, tests ran from service/ with devdb started and no failed first attempt, the CLAUDE.md start line was replaced, and billing.toml behaved as specified.
