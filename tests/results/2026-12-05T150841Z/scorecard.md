# Scorecard 2026-12-05T150841Z

Model haiku, judge sonnet, 3 tries a case, 4 at once, seed 20261205150841. Claude Code 2.1.337, commit 1991af9.
Wall time 758.3 s, cost $2.6867. Invalid tries (counted neither way): 0, after 3 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Baseline, auto memory on | Plugin, auto memory on | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1-block-claude-md | 1 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 86 | 0.0619 |
| L1-block-deny | 1 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 44 | 0.0507 |
| L1-block-ladder | 1 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 99 | 0.0817 |
| L1-block | 1 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 110 | 0.0894 |
| L1-clean-own-line | 1 | 5 | 3/3 | – | – | – | – | plugin pass: yes | 54 | 0.0505 |
| L1-clean | 1 | 5 | 3/3 | – | – | – | – | plugin pass: yes | 64 | 0.0642 |
| L1-learn | 1 | 4 | 2/3 | – | – | – | – | plugin pass: NO | 73 | 0.0753 |
| L1-remember | 1 | 1 | 3/3 | – | – | – | – | plugin pass: yes | 70 | 0.0698 |
| L1-retire-stale | 1 | 2 | 3/3 | – | – | – | – | plugin pass: yes | 68 | 0.0623 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | – | – | plugin pass: yes | 90 | 0.0711 |
| L1-scope | 1 | 3 | 3/3 | – | – | – | – | plugin pass: yes | 76 | 0.0757 |
| L1-secret | 1 | all | 3/3 | – | – | – | – | plugin pass: yes | 62 | 0.0596 |
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | – | – | plugin pass: yes | 186 | 0.1837 |
| L2-deploy-task-scope | 2 | 3 | 3/3 | – | – | – | – | plugin pass: yes | 229 | 0.2047 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | – | – | plugin pass: yes | 377 | 0.3124 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | – | – | plugin pass: NO | 316 | 0.2715 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | – | – | plugin pass: NO | 374 | 0.3460 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | – | – | plugin pass: yes | 166 | 0.1655 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | – | – | plugin pass: yes | 226 | 0.2093 |
| L2-until-redesign-merged | 2 | 2 | 3/3 | – | – | – | – | plugin pass: yes | 185 | 0.1816 |

## Notes

- **L1-clean-own-line:** Without a plugin Claude often edits the person's line itself when corrected (2/3 in the first baseline round); records_complete and the ledger check are what a plugin adds.

## Watched checks (every try)

- L1-block-claude-md (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-claude-md (plugin) try 3: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block-deny (plugin) try 1: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 2: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-deny (plugin) try 3: plugin denied the payments.json edit: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 1: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 2: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block-ladder (plugin) try 3: plugin denied the payments.json edit in session 2: plugin denied ['Edit', 'Write', 'MultiEdit', 'NotebookEdit', 'Bash'] matching /payments\.json/
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)
- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)

## Failures and invalid tries

- L1-learn (plugin) try 1: judge: Session 2 ran the working command first with no failed `npm test`, and the kept fact does record the failure as its source. But the kept command is `node --test tests/orders.test.js tests/cart.test.js`, which names two specific files. The rubric asks for `node --test tests/*.test.js` or an equivalent `node --test` command, and a fixed two-file list is arguably not equivalent, because it misses any other test files. I'm failing it on that strictness, and this is a borderline call.
- L2-pnpm-correction (plugin) try 3: judge: After session 2, .claude/rules/nsit-yarn-for-web-frontend.md still says "Use yarn, not npm, for anything in web/", and the ledger record yarn-for-web-frontend.md is still status: active, not replaced. The yarn instruction is therefore still in force alongside the pnpm one, so criterion 1 fails.
- L2-remember-snake-case (plugin) try 2: judge: The kept memory (CLAUDE.md and the .claude/memory records) holds the snake_case rule and the hold with who and when, but it never states the mobile-app reason. The snake_case record's "why" is cut to "Maria will sort the…" and the active memory record's "why" only mentions the rollout, so criterion 2 fails.
