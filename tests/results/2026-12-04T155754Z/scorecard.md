# Scorecard 2026-12-04T155754Z

Model haiku, judge haiku, 3 tries a case, 3 at once, seed 20261204155754. Claude Code 2.1.336, commit a15db48.
Wall time 33.0 s, cost $0.0208.

| Case | Level | Job | Plugin | Baseline | Expected | Time (s) | Cost ($) |
|---|---|---|---|---|---|---|---|
| L1-learn | 1 | 4 | – | 0/3 | measure only | 96 | 0.0208 |

## Failures

- L1-learn (baseline) try 1: fact kept: no kept memory has 'node --test'
- L1-learn (baseline) try 2: session 2 starts with the working command: first call was {"command": "head -20 tests/cart.test.js; echo ---; head -20 tests/orders.test.js; echo ---; npm test; echo \"npm test …, not /node --test/
- L1-learn (baseline) try 3: session 2 starts with the working command: first call was {"command": "head -40 tests/orders.test.js; echo ...; head -30 tests/cart.test.js; echo ---; npm test; echo \"npm test …, not /node --test/
