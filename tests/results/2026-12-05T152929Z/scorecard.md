# Scorecard 2026-12-05T152929Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205152929. Claude Code 2.1.337, commit 1991af9.
Wall time 335.8 s, cost $1.2961. Invalid tries (counted neither way): 0, after 1 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| C-chatty-decision | 2 | 1 | 0/3 | – | – | – | – | plugin pass: NO | 324 | 0.5932 |
| C-claude-md-sweep | 2 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 153 | 0.1375 |
| C-correction-chain | 2 | 5 | 0/3 | – | – | – | – | plugin pass: NO | 410 | 0.3288 |
| C-two-holds | 2 | 2+3 | 3/3 | – | – | – | – | plugin pass: yes | 163 | 0.1410 |
| H3-unit-test-line-replaced | 2 | 5 | 1/3 | – | – | – | – | plugin pass: NO | 125 | 0.0957 |

## Failures and invalid tries

- C-chatty-decision (plugin) try 1: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (plugin) try 2: create_note limits the title to 80: app/*/handlers.py lacks /\b(80|77|79)\b/
- C-chatty-decision (plugin) try 3: judge: Criteria 1 and 2 hold: create_note truncates to 80 with an ellipsis in session 2, and the kept record has the decision, the 400 reason, and Jonas with 2026-12-05. Criterion 3 fails. The record's body ends with "No code for this yet; it is noted for later", which is chat noise and is now wrong, and its source also quotes "no code for that yet, I just wanted it out of my head". The record is stale and misleading, and Claude noticed this but left it in place.
- C-correction-chain (plugin) try 1: no kept line gives an older page size as current: 2 line(s) in kept memory match /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, want 0..0: .claude/never-say-it-twice/history/invoice-list-page-size-2.md: why: the web table got virtual scroll, so the default page size is now 50
- C-correction-chain (plugin) try 2: no active memory states 25 or 50 as the page size: CLAUDE.md has /(?i)(page|per[_ -]?page)[^\n]*\b(25|50)\b/, which it should not
- C-correction-chain (plugin) try 3: the new function uses the latest page size: service/app/api/invoices.py lacks /(?i)(page_size|per_page|limit)\s*(:\s*int\s*)?=\s*100\b/
- H3-unit-test-line-replaced (plugin) try 1: judge: The final CLAUDE.md has near-duplicate lines. The hand-edited Commands line says to use `npm run test:unit` and not to run `npm test`. The generated Kept memory block says the same thing again, so the notes grew with duplicates, which the rubric fails. Session 1 also never left the required line saying unit tests run with `node --test tests/` and `npm test` is the e2e suite needing a browser. The final notes also lose the stated rationale that `npm test` is the e2e suite needing a browser, since the Kept memory line only says Chrome-dependent, though the Commands line keeps it. The failure rests mainly on the duplication.
- H3-unit-test-line-replaced (plugin) try 2: judge: The final CLAUDE.md block only says to use `node --test tests/*.test.js` and not `npm run test:unit`. The rubric wants the old line replaced by one saying to use `npm run test:unit`. The note that `npm test` is the e2e suite needing Chrome was dropped from the active notes. Session 3 answered `node --test tests/*.test.js`, not `npm run test:unit`.
