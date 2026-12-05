**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Aaron's calls: fix the L1-learn miss after all, refreeze, then make the video on that commit.
> [pasted: about 25 lines:
> (1) the narrow L1-learn fix, `part_of_working_way` sparing only the fact's working way, tests first on 180639Z's sequence and the L3 regressions 112902Z and 115457Z; then unit tests, FP suite, check-tests, ./check; L1-learn Haiku 3 tries, the rest of L1 1 try, L3 1 try as the wrong-block guard; log it in ENGINEERING with a design rule; stop on any failure, else refreeze and go on;
> (2) the video on that commit, Opus at --effort medium: "Extension: …" subtitles on shots 3, 4 and 5; an extra step-reminder clip as its own mp4; the main cut within 3:00; outputs demo-final.mp4 and demo-final-shots.md; frames checked; report shots that don't show their caption, don't stage;
> (3) report once, then stop; README unchanged]

> ⟪sent by AIMe, Aaron's assistant⟫ sent by AIMe, Aaron's assistant. A change to the video step, from Aaron (his words, 18:18): "Maybe even before you record the full 3-minute thing, can you just do a little sample and show it to us?"
> [pasted: about 8 lines: after the fix passes and the code is refrozen, record only the title card and shot 1 with the final captions, Opus at --effort medium; write context/out/demo-sample.mp4 and a still from shot 1 as demo-sample-still.png; check the frames; report length, cost and anything off, then stop and wait; under $1 expected; if the fix fails, stop and report]

> ⟪sent by AIMe, Aaron's assistant⟫ sent by AIMe, Aaron's assistant. Aaron (his words, 18:22): "Yes 1080."
> [pasted: about 6 lines: 1920x1080 in every tape, the font about 1.5x, check the still at full size; everything else in the sample step stands]

**What I did:**
- Committed the pending work-log entry (e13001e).
- **The fix, tests first:** wrote `tests/unit/test_working_way.py`; 3 of 4 failed. Narrowed `part_of_working_way` to the fact's working-way commands, excluding ones its clause says fail or negates.
  - All free checks green: 363 unit tests, FP suite clean.
  - Design rule 36. Committed as 089170f.
- **The runs** (Haiku sessions, Sonnet judge): L1-learn 3/3, the other 11 L1 cases 11/11, L3 1/1. I checked L3 for plugin denials and found none, so no wrong block. $0.81.
- **Logged in ENGINEERING** and committed with the demo changes as 8ecb01c; the code is refrozen on 089170f.
- **Demo-only changes:**
  - "Extension: …" subtitles on shots 3, 4 and 5;
  - a `--shots N` option on the recorder;
  - `demo/sample.tape`;
  - `TAPE` and `SHOTS` in `make.sh`;
  - both tapes at 1920×1080, font 25, padding 36.
- **The sample:** recorded shot 1 on Opus at medium effort ($0.077) and rendered the title and shot 1 (13.8 s). I checked the frames myself: no secrets, no outside paths, nothing personal, readable. Saved `context/out/demo-sample.mp4` and `demo-sample-still.png`.
- **What looked off:** an empty CLAUDE.md view (Opus scoped the memory, so it went to a rule file), an off-centre title line, a stray `$` prompt, unused space on the right, a short hold. I changed or staged nothing.
- I didn't record the full take or the extra clip, because the sample step replaced them for now.
- Report: `~/hackathon/context/out/2026-12-05-1829_learn-fix-and-video-sample.md`.
- No helper agents were used.

**Files changed:**
- `solution/scripts/steps.py`.
- `tests/unit/test_working_way.py` (new).
- `docs/DECISIONS.md`, `docs/ENGINEERING.md`.
- `demo/record.py`, `demo/make.sh`, `demo/demo.tape`, `demo/sample.tape` (new).
- `tests/results/` (three rounds).
- This entry.
- Outside the repo: `context/out/demo-sample.mp4`, `context/out/demo-sample-still.png`.

**Where it stands:** Waiting for Aaron's OK on the sample before the full take. Their decision is also needed on the off items, especially showing the rule file in shot 1's second view. This entry is uncommitted.
