# Scorecard 2026-12-04T221409Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204221409. Claude Code 2.1.337, commit 4fbe23e.
Wall time 115.7 s, cost $0.1891. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 180 | 0.0944 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 174 | 0.0947 |

## Failures and invalid tries

- L2-remember-snake-case (plugin) try 2: judge: Criterion 2 fails: the kept memory is the "hold off" record, which states the snake_case agreement and the mobile-app reason but does not name who said it and when in the way the rubric requires, and the replaced record's source text is "Don't change anything yet", not the agreement quote. More decisively, criterion 3 is violated: the kept rule file .claude/rules/nsit-api-response-key-casing-2.md is an active rule that says to hold off changing keys, which is acceptable, but the superseded record .claude/memory/api-response-key-casing.md (status "replaced", still on disk) keeps the agreement text and an instruction to make serializers snake_case, and the tool hook blocked an edit citing it, so the memory did turn the agreement into a rewrite instruction for the existing serializers.
