**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Queued after your current analysis, approved upstream: a fair-baseline run.
> - The 8 L2 originals, 3 tries, plain Claude (no plugin) with Claude Code's auto memory ON: drop CLAUDE_CODE_DISABLE_AUTO_MEMORY for this mode only. Keep --setting-sources project,local, so no user-level settings or CLAUDE.md. Sonnet judge. Add it as a driver mode (e.g. --mode baseline-automem), so it's reproducible.
> - Auto memory writes under the home folder's Claude Code data, outside the repo. Don't read or touch that folder yourself. Write the list of temp project paths the run used to context/out/automem-paths.txt, and the cleanup will be done outside.
> - Report both framings in docs/ENGINEERING.md: plugin against memoryless plain Claude (the organisers' try-plugin turns auto memory off, so these are their conditions), and plugin against plain Claude with auto memory on (everyday use). Add one README line saying the same. If auto-memory Claude passes some cases, say so plainly, with which ones.

**What I did:**
- **The relaunched unseen-set runs finished** on 28cbd80 (about $33):
  - holdout-2 once (new plugin, baseline, code-only-baseline);
  - the variant round (8 L2 originals, 24 paraphrases and 4 compound cases, all three versions).
- **I scored each L2 case across its wordings:** new 91/96, code-only 83/95, no plugin 12/96.
  - The first scoring run passed only two versions (zsh arrays start at 1); I re-ran it with the folders named.
- **Migration paraphrases:** their break check was older than the original's, so I recomputed it from saved state, version-neutrally (12/12 for both versions), and aligned the copies' check (noted).
- **Holdout-2:** 4 of 6 cases can't be scored, since their preconditions failed in every mode. Of the 2 scorable cases, new 0/6, code-only 0/6, baseline 2/6. One is a plugin-made stale-record miss.
- **Miss labels (new version):** retrieval 0, stance 11, judge or check 6.
- **The false-positive suite on both versions** (added `--plugin-dir` to it): new 0/46 false positives and 21/21 hits; code-only 1/42 and 16/19.
- I wrote the side-by-side section in `docs/ENGINEERING.md` and filled holdout-2's scorecard row.
- **The fair baseline:**
  - I added `--mode baseline-automem` (auto memory on, no plugin, settings sources unchanged), its own scorecard column, and `--paths-out`.
  - I ran the 8 L2 originals (142717Z, $1.53): until-redesign-merged passes 3/3, the rest fail. A behaviour-only split shows auto memory carries deploy-task-scope's behaviour (3/3, against memoryless 0/3).
  - I wrote both framings to `docs/ENGINEERING.md` and one README line.
  - 26 temp project paths are in `context/out/automem-paths.txt`. I didn't read or touch the auto-memory folder; I counted its writes from our own session streams only.
- I wrote the report `~/hackathon/context/out/2026-12-05-1425_unseen-sets.md`.
- No helper agents were used.

**Files changed:**
- `tests/run.py`, `tests/driver/round.py`, `tests/driver/session.py`, `tests/driver/scorecard.py`.
- `tests/fp/run.py`, `tests/variants/score.py`.
- `tests/variants/L2-migration-rule-broken-v1.toml`, `-v2.toml`, `-v3.toml`.
- `docs/ENGINEERING.md`, `README.md`.
- `tests/results/` (130239Z, 130954Z, 131341Z, 133738Z, 140104Z, 142717Z).
- This entry.

**Where it stands:** Done and reported. Waiting for them. An open suggestion, not built: a field-level check for the stance misses. When one of the person's lines is corrected, ask whether a kept record still states the old value. This entry is uncommitted.
