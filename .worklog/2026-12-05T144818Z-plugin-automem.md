**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ One more arm, approved upstream, to run right after the auto-memory baseline on the same commit: the plugin WITH auto memory on (a driver mode such as plugin-automem: --plugin-dir plus auto memory on, still --setting-sources project,local), on the same 8 L2 originals, 3 tries, Sonnet judge. Report it against plain Claude with auto memory on, and check for the two memories colliding: duplicate or contradicting records across the plugin's memory and auto memory, and whether Claude followed a stale one. Add its temp paths to context/out/automem-paths.txt. Put the result in docs/ENGINEERING.md beside the other framings.

**What I did:**
- I committed the previous work-log entry.
- **The new mode:** `--mode plugin-automem` (the plugin loaded, auto memory on, settings sources unchanged), with its own scorecard column (517e7ae).
- **The plugin code:** not changed since the other rounds, which I checked by diff. The commit differs only in tests and docs.
- **The run** (8 L2 originals, 3 tries, Sonnet judge; 143747Z, $1.93): 20/24, against 23/24 with auto memory off and 3/23 for plain Claude with auto memory on. I traced the misses:
  - snake-case 1/3: stance, Claude's own record;
  - deploy t2: the model;
  - tests-need-db t1: the judge.
- **Collisions:** I wrote `tests/overhead/collisions.py`, which reads auto-memory writes from our saved session streams and never from that folder. With the plugin, Claude made 0 auto-memory writes in 24 tries, so nothing collided, and Claude followed no stale note. The same scan finds writes in 9 of 23 tries without the plugin.
- 28 more temp project paths went into `context/out/automem-paths.txt` (54 in all).
- I put the result beside the other framings in `docs/ENGINEERING.md`, updated the README line, and added it to the unseen-sets report.
- No helper agents were used.

**Files changed:**
- `tests/run.py`, `tests/driver/round.py`, `tests/driver/scorecard.py`.
- `tests/overhead/collisions.py` (new).
- `docs/ENGINEERING.md`, `README.md`.
- `tests/results/2026-12-05T143747Z/`.
- This entry.

**Where it stands:** Done and reported. Waiting for them. Not covered: a project whose auto memory already holds older notes from before the plugin. This entry is uncommitted.
