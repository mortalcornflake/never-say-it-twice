**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Please stop the long runs now (holdout-2, the variant round and the baseline) before they spend much. Kill their runner and sessions, delete their partial results, and count nothing from them. Holdout-2 is run once, so it must run on the best version of the plugin, and two things come first:
> 1. The judge read retired history records as memory still kept. The organisers' model reads what the plugin keeps too, so this is a real score risk, not only judge noise. Move history out of the memory folder: .claude/memory/ holds only live records. Put replaced and retired records in the plugin's own state folder (e.g. .claude/never-say-it-twice/history/), each marked "REPLACED (not in effect)" or "RETIRED" in its first line. Update the README's what-it-writes section. Unit test.
> 2. A regression round with the Sonnet judge, not Haiku: L1 and L2, plugin only, one commit. That tells real regressions apart from Haiku's noise. Before G5, L1 was 12/12 on Sonnet. If anything is a plugin cause, fix it, then re-run the affected cases only.
> Then relaunch holdout-2 (once), the variant round (all wordings plus the compound cases), the code-only-baseline comparison and the baselines, all on that one commit. Report briefly before the relaunch.

**What I did:**
- **The stop:** I stopped the background runner; no runner or claude processes were left. I deleted the partial results folder `tests/results/2026-12-05T123335Z` (holdout-2's first tries) and six temp project copies. Nothing from that run is counted.
- **History (eeea52c):** I moved it out of `.claude/memory/` into `.claude/never-say-it-twice/history/`, with a first-line `REPLACED (not in effect)` or `RETIRED (not in effect)` mark. I updated the README, the docs and the unit tests.
- **Regression round** (L1 and L2, plugin only, Sonnet judge, 124149Z on eeea52c): L1 11/12, L2 6/8. I traced the misses:
  - L1-retire-until: a harness check reading only `.claude/memory/`;
  - L2-snake-case: the hold guard missed same-topic replacement (plugin);
  - L2-tests-need-db: a learned fact scoped to a folder wasn't served for the test command (plugin).
- **Fixes:** the plugin in 496d67e, the harness in 29447b4 (the history reader).
- **Re-ran only the affected cases:** L1-retire-until 3/3, L1-learn 3/3, L2-tests-need-db 3/3, L2-snake-case 2/3. The miss is the model: it converted code instead of keeping the agreement.
- I wrote the brief report `~/hackathon/context/out/2026-12-05-1302_before-relaunch.md`.
- **Relaunched on 28cbd80:**
  - holdout-2, once (new plugin, baseline, code-only-baseline);
  - the variant round (8 L2 originals, 24 paraphrases and 4 compound cases), with the new plugin, code-only-baseline and the baseline.

  Everything uses the Sonnet judge.
- No helper agents were used this time.

**Files changed:**
- `solution/scripts/ledger.py`, `solution/scripts/serve.py`.
- `tests/driver/checks.py`.
- `tests/unit/`: `helpers.py`, `test_record.py`, `test_g3g.py`, `test_g3j.py`, `test_review2.py`, `test_contradict.py`, `test_g5.py`.
- `README.md`, `docs/DECISIONS.md`, `docs/ENGINEERING.md`.
- `tests/results/` (124149Z and the re-runs).
- This entry.

**Where it stands:** Not finished. The relaunched unseen-set runs are in progress. Still to do after them:
- the retrieval or stance label on each miss, with totals;
- the code-only-baseline comparison table in `docs/ENGINEERING.md`;
- the report.

This entry is uncommitted.
