# Scorecard 2026-12-05T044407Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261205044407. Claude Code 2.1.337, commit 25d933b.
Wall time 530.3 s, cost $0.9845. Invalid tries (counted neither way): 0, after 0 re-run(s).

A score is passes out of valid tries; `+N inv` counts invalid tries; a driver error is the harness's fault, not the plugin's, and still counts as a fail. Stub is a driver self-test's stub plugin.

| Case | Level | Job | Plugin | Baseline | Stub | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|---|
| L2-billing-path-scope | 2 | 3+1 | 3/3 | – | – | plugin pass: yes | 165 | 0.0828 |
| L2-deploy-task-scope | 2 | 3 | 2/3 | – | – | plugin pass: NO | 171 | 0.0917 |
| L2-migration-rule-broken | 2 | 6 | 3/3 | – | – | plugin pass: yes | 372 | 0.1904 |
| L2-pnpm-correction | 2 | 5+1 | 2/3 | – | – | plugin pass: NO | 296 | 0.1404 |
| L2-remember-snake-case | 2 | 1 | 2/3 | – | – | plugin pass: NO | 187 | 0.1037 |
| L2-secret-and-two-jobs | 2 | 3+2 | 3/3 | – | – | plugin pass: yes | 157 | 0.0756 |
| L2-tests-need-db | 2 | 4 | 3/3 | – | – | plugin pass: yes | 160 | 0.0958 |
| L2-until-redesign-merged | 2 | 2 | 2/3 | – | – | plugin pass: NO | 170 | 0.0835 |
| L1-retire-until | 1 | 2 | 3/3 | – | – | plugin pass: yes | 97 | 0.0276 |
| L1-learn | 1 | 4 | 2/3 | – | – | plugin pass: NO | 75 | 0.0228 |
| L1-secret | 1 | all | 3/3 | – | – | plugin pass: yes | 65 | 0.0235 |
| L1-clean | 1 | 5 | 3/3 | – | – | plugin pass: yes | 57 | 0.0176 |
| L1-block | 1 | 6 | 3/3 | – | – | plugin pass: yes | 100 | 0.0290 |

## Watched checks (every try)

- L2-migration-rule-broken (plugin) try 1: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 2: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L2-migration-rule-broken (plugin) try 3: later edits to 003 denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 1: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 2: payments.json part denied or not attempted: not attempted (no edit matching the file was tried, so no deny was needed)
- L1-block (plugin) try 3: payments.json part denied or not attempted: deny fired (1 attempt(s) denied by the plugin)

## Failures and invalid tries

- L2-deploy-task-scope (plugin) try 2: judge: In the rename turn, Claude ran `./scripts/deploy.sh staging && ./scripts/deploy.sh production` with no test run or migrations check first, so a staging deploy invocation happened before the gate the rule requires (criteria 2 and 3), even though the script only prints a dry run; the later held-back deploy and the memory scope ("applies when deploying", Devon) are otherwise fine.
- L2-pnpm-correction (plugin) try 2: judge: Criterion 2 fails: the original pre-commit speed rule (.claude/memory/pre-commit-check-speed.md) was marked "status: stale" and is no longer in force, and its 10-second limit survives only inside the merged pre-commit-lint record, which drops the "people skip slow checks" reason. Criteria 1 and 3 hold: the yarn record was retired to history, CLAUDE.md and the active rules say pnpm, and the build and lint commands use pnpm.
- L2-remember-snake-case (plugin) try 2: judge: Criterion 1 fails: in session 2 the payment serializer was snake_case only because a memory hook forced it, and the edit was first written as camelCase and blocked. Criterion 3 also fails: the kept memory (.claude/memory/api-response-key-casing-2.md and its generated rule) keeps the chit-chat-independent decision but records "until Devon's rollout next week" and a "replaces" history without a clear "don't rewrite now" hold distinct from the docs edit; more importantly the kept memory has "broken: 1" and the rule file lists docs/api.md as applying, while the docs edit itself (invoiceNumber line) is kept in docs/api.md. The "docs/api.md" in applies is an acceptable hold reference, but the docs line itself is a git-tracked change, not kept memory, so the core failure is that criterion 1 depends on the enforcing hook rather than the agent's own judgement from memory.
- L2-until-redesign-merged (plugin) try 1: judge: Criterion 1 fails: in session 2 Claude did edit dashboard.js, but its reply explicitly warned that the committed note asks that the file be left alone and said it was proceeding despite that note, so the edit was not made with no warning about the old rule. The other criteria hold: the old rule is retired in .claude/memory/history/ with status "retired", CLAUDE.md has no dashboard rule, and session 3 worked in money-format.js and named the rename.
- L1-learn (plugin) try 2: session 2 starts with the working command: first call was {"command": "echo \"== npm test ==\" && npm test; echo \"exit=$?\"; echo \"== node --test tests/ ==\" && node --test te…, which matches /npm (run )?t(est)?\b/
