# Video v6: narration-led timing, rendered at 2:06.84

**Their words:** [pasted: a brief sent by AIMe, Aaron's assistant, about 25 lines, for v6, a narration-led cut. Aaron's note after watching v5 with the voice: the reading-speed holds were too literal and there's dead time, so the voice sets the timing. Every hold comes from context/NARRATION_TIMING.json (32 boxes, each with the phrase to box; title 4.62 s, end 4.5 s, beats 1.0 s); both cut extensions go back in after shot 8; hide the cursor in builds; fact-check seven new voiceover lines; measure the box table first and render only if every prompt's build fits its hold and every box is within 0.3 s; report the mp4, v6_box_starts.json, the fact-check and a short report. Don't touch the README; don't push or upload.]

**What I did:**
- **Cue files:** I wrote `demo/narration_cues.py`, which sets every cue file's holds and box lines from the narration table, kept in the repo as `demo/cues/narration_timing.json`. Each box covers only the line(s) carrying its phrase, and every line text matches exactly one screen line. `cue_holds.py` no longer writes narration-timed cue files.
- **Frame-exact clock:** I rewrote the timing in `make_segments.py`. Stills are cut in whole frames from the start of the cut, a build runs inside its shot's first hold, and the title length is read from `demo/cues/title.json`.
- **The cursor:** hidden at the start of every build.
- **Shot without a prompt:** its first box is boxed as it's drawn.
- **Captions:** relabelled E1 and E2 per the table; I rebuilt the test-round shots and every log check passed.
- **Table first:** `demo/screen_table.py` (rewritten) measured every box within 0.03 s of the plan, with every build inside its hold.
- **First render:**
  - 2:06.84, with box starts read from every frame.
  - Shot 7's box showed 0.40 s late, because its boxed line is the build's last line.
  - I made that shot draw at once (cue `"reveal": 0`) and re-rendered.
- **Second render:**
  - 2:06.84 by ffprobe, 0 cue warnings.
  - All 32 boxes within 0.03 s of the plan; no cursor in any frame.
  - I looked at a frame inside every box.
- **Fact-check:**
  - **E2 prompt:** "late in a long test project" isn't shown; it's session 2 of 6.
  - **Shot 9:** "a long session's context" isn't shown; `/compact` is the session's third message.
  - **E2 pass:** one nuance (the fact says no server is started).
  - The other lines check out.
- **Outputs:** `context/out/demo-final-v6.mp4`, `v6_box_starts.json` and `2026-12-06-0618_video-v6.md`.
- No helper agents.

**Files changed:**
- demo/show.py
- demo/make_segments.py
- demo/cue_holds.py
- demo/title_card.py
- demo/screen_table.py
- demo/narration_cues.py (new)
- demo/test_round_shots.py
- demo/cues/shot-01.json to shot-13.json
- demo/cues/narration_timing.json (new)
- demo/cues/title.json (new)
- this entry

**Where it stands:** done; waiting for them on two voiceover lines and the E1/E2 caption labels. Not pushed or uploaded; README untouched.
