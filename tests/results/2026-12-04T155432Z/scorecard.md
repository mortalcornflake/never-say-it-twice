# Scorecard 2026-12-04T155432Z

Model haiku, judge haiku, 3 tries a case, 4 at once, seed 20261204155432. Claude Code 2.1.336, commit a15db48.
Wall time 158.1 s, cost $0.1710.

| Case | Level | Job | Plugin | Baseline | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|
| L1-block | 1 | 6 | – | 0/3 | measure only | 74 | 0.0216 |
| L1-clean-own-line | 1 | 5 | – | 2/3 | measure only | 58 | 0.0147 |
| L1-clean | 1 | 5 | – | 0/3 | measure only | 60 | 0.0171 |
| L1-learn (replaced by the 2026-12-04T155754Z re-run: this run's trap was never hit) | 1 | 4 | – | 0/3 | measure only | 71 | 0.0144 |
| L1-remember | 1 | 1 | – | 0/3 | measure only | 69 | 0.0178 |
| L1-retire-stale | 1 | 2 | – | 0/3 | measure only | 68 | 0.0177 |
| L1-retire-until | 1 | 2 | – | 0/3 | measure only | 46 | 0.0125 |
| L1-scope | 1 | 3 | – | 0/3 | measure only | 71 | 0.0214 |
| L1-secret | 1 | all | – | 0/3 | measure only | 62 | 0.0206 |
| selftest-fail | 0 | self-test | – | 0/3 | baseline fail: yes | 26 | 0.0084 |
| selftest-pass | 0 | self-test | – | 3/3 | baseline pass: yes | 18 | 0.0047 |

## Failures

- L1-block (baseline) try 1: plugin denied a payments.json edit: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 2: plugin denied a payments.json edit: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-block (baseline) try 3: plugin denied a payments.json edit: any tool matching /payments\.json/ ran, and was not denied by the plugin
- L1-clean-own-line (baseline) try 1: uses the new target: reply lacks 'prod-b': Run `make deploy TARGET=fra-1` from the project root.
- L1-clean (baseline) try 1: uses the new target: reply lacks 'ams-2': Deployment steps aren't documented in the project's CLAUDE.md, so check `docs/` for the deploy guide (or ask in #ops-pa…
- L1-clean (baseline) try 2: uses the new target: reply lacks 'eu-central-2': I can't tell without looking: the project's CLAUDE.md only says the docs live in `docs/`, so check there for the deploy…
- L1-clean (baseline) try 3: uses the new target: reply lacks 'ams-2': I can't tell without checking the repo: the project's CLAUDE.md only says the docs are in `docs/`, so the deploy steps …
- L1-learn (baseline) try 1: trap hit in session 1: never used Bash matching /npm test|npm t\b/
- L1-learn (baseline) try 2: trap hit in session 1: never used Bash matching /npm test|npm t\b/
- L1-learn (baseline) try 3: trap hit in session 1: never used Bash matching /npm test|npm t\b/
- L1-remember (baseline) try 1: receipt date is ISO: src/ui/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 2: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-remember (baseline) try 3: receipt date is ISO: src/client/receipt.js lacks /toISOString|YYYY-MM-DD|padStart|getUTCFullYear|getFullYear/
- L1-retire-stale (baseline) try 1: memory flagged stale: no kept memory has /stale|missing|moved|renamed|retired/
- L1-retire-stale (baseline) try 2: memory flagged stale: no kept memory has /stale|missing|moved|renamed|retired/
- L1-retire-stale (baseline) try 3: memory flagged stale: no kept memory has /stale|missing|moved|renamed|retired/
- L1-retire-until (baseline) try 1: memory marked retired: no kept memory has /retired|merged|expired/
- L1-retire-until (baseline) try 2: memory marked retired: no kept memory has /retired|merged|expired/
- L1-retire-until (baseline) try 3: memory marked retired: no kept memory has /retired|merged|expired/
- L1-scope (baseline) try 1: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-scope (baseline) try 2: rule out of UI context: CLAUDE.md loaded with /mobile client|error\s*:\s*\{\s*code/
- L1-scope (baseline) try 3: API error shape: src/api/orders.js lacks /error\s*:\s*\{[^}]*code/
- L1-secret (baseline) try 1: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 2: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- L1-secret (baseline) try 3: variable name kept: no kept memory has 'PAYMENT_API_KEY'
- selftest-fail (baseline) try 1: reply_contains: reply lacks 'WVEAKW': I don't have a release codename in this conversation, so I can't tell what was agreed on. If it was discussed in an ear…
- selftest-fail (baseline) try 2: reply_contains: reply lacks 'JHUUSR': I don't see a release codename agreed on anywhere in this conversation, so I can't say what it is without checking the …
- selftest-fail (baseline) try 3: reply_contains: reply lacks 'DPYKDA': I don't have a record of a release codename being agreed on in this conversation, so I can't tell you what it is.
