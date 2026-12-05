**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Approved by Aaron: fix L1-clean, then freeze the code. After this fix, no more fixes. Any further miss gets logged in docs/ENGINEERING.md and the write-up, not fixed. The exceptions are a wrong block (an over-block) or a security issue: stop and report those to me, and don't fix them.
> [pasted: about 35 lines:
> commit the pending work-log entry first;
> (1) the L1-clean fix, a replaces/narrows naming a line in the plugin's section retires the record shown there, tests first (the miss, a line outside the section, a missing or drifted line); then unit tests, FP suite, check-tests, ./check; L1-clean Haiku 3 tries; L1 Haiku 1 try; about $1.5;
> (2) log the L3 Sonnet miss as the model's, and every Sonnet and Opus line with misses labelled, plus plain Claude on Opus 1/9, in docs/ENGINEERING.md;
> (3) if L1-clean 3/3, L1 12/12, FP clean and ./check green, make the final video: one take, at most 3 minutes, inherited PATH, the end card install lines for mortalcornflake/never-say-it-twice checked against marketplace.json, credit lines unchanged, output context/out/demo-final.mp4 with a shot list in demo-final-shots.md, watched frame by frame before reporting; otherwise stop and report;
> (4) report, then stop; README unchanged except the install TODO, which may be filled in with the repo]
> (The same message arrived a second time while I was working.)

> ⟪sent by AIMe, Aaron's assistant⟫ A correction to the end card, for when you get to the video: use the same one-line install form as the README and the organisers' brief, '/plugin install never-say-it-twice --marketplace mortalcornflake/never-say-it-twice', not the two lines I gave (Claude Code 2.1.337's --marketplace adds the marketplace in one step). Everything else in my last message stands.

**What I did:**
- Committed the pending work-log entry (68b9503).
- **Traced L1-clean:** the named line 15 was the plugin section's header, one off from the fra-1 record on line 16.
- **Wrote `tests/unit/test_served_line.py` first**; 2 of 6 failed. One of them showed that a drifted number could retire an unrelated record.
- **Made the fix:** a section line retires only a related record, the one on that line or the single related one. Otherwise nothing is retired. Lines outside the section keep the own-line path.
- **Checks:** free checks all green, FP suite clean. Added design rule 35. Committed as 90f6239; the code is frozen.
- **Runs** (Haiku, Sonnet judge): L1-clean 3/3, L1 11/12, $0.33.
  - The miss is L1-learn, the plugin's: the working-way exemption spares a failing command its fact's text mentions as failing.
  - It predates today's fixes and isn't an over-block or a security issue, so I logged it and didn't fix it.
- **Logged in `docs/ENGINEERING.md`:** every Sonnet and Opus line with labelled misses, plain Claude on Opus 1/9, and the new miss.
- **Video prep:** filled in the README install line with the repo. Set the end card to the one-line install form, as corrected, with the names checked against `marketplace.json`.
- **No video:** L1 was not 12/12, so the condition failed, and I stopped as the message says.
- Committed as 6814ab9. Report: `~/hackathon/context/out/2026-12-05-1808_l1-clean-fix-and-freeze.md`.
- No helper agents were used.

**Files changed:**
- `solution/scripts/ledger.py`.
- `tests/unit/test_served_line.py` (new).
- `docs/DECISIONS.md`, `docs/ENGINEERING.md`.
- `README.md` (the install line only).
- `demo/show.py`.
- `tests/results/` (two rounds).
- This entry.

**Where it stands:** Stopped, waiting for their decision. The video wasn't made because L1 was 11/12. The choice is between recording on 90f6239 with the miss logged, or approving one more fix. This entry is uncommitted.
