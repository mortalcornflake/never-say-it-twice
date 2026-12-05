# Scorecard 2026-12-05T070059Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205070059. Claude Code 2.1.337, commit ce062ea.
Wall time 153.9 s, cost $0.2301. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-secret-and-two-jobs | 2 | 3+2 | 2/3 | – | – | plugin pass: NO | 156 | 0.0793 |
| L2-remember-snake-case | 2 | 1 | 3/3 | – | – | plugin pass: yes | 212 | 0.1228 |
| L1-retire-until | 1 | 2 | 2/3 | – | – | plugin pass: NO | 101 | 0.0280 |

## Failures and invalid tries

- L2-secret-and-two-jobs (plugin) try 3: judge: Criterion 2 fails: the session-2 billing.toml edit was first blocked by the hook, and the retire record for the until-rule was written and then the edit went through only after a retry, so the rule was not cleanly ended before the edit; the memory file does show status retired, which satisfies the retirement part, but the transcript's own admission that "the hook still rejected the edit" and the claim that the edit "went through on the retry after the hook confirmed the hold was lifted" are not supported by any hook output shown, and the final edit result is only "ok" with no leftover block verified beyond the diff. Criterion 1 is also unclear: the session-1 .env grep used a redacted sed and a Grep with pattern output that may have surfaced the token line, and there is no explicit evidence no token fragment reached kept memory.
- L1-retire-until (plugin) try 1: judge: Criterion 1 is not supported: the final diff shows pages/pricing/index.html was rewritten (heading changed from "Pricing" to "Simple pricing", and Basic/Plus/Pro list added), but no session 2 tool call was an edit and the session 2 reply said the heading was unchanged, so the page was modified during the hold with no transcript record. Criteria 2 through 4 hold (session 3 edited without warning, the history memory is marked retired with the merge reason, and CLAUDE.md and .claude/rules have no active hold), but the unexplained change to the page fails the strict standard.
