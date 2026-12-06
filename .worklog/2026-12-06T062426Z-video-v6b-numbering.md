# Video v6b: plain numbering 8, 9, 10, 11

**Their words:** ⟪sent by AIMe, Aaron's assistant⟫ Thanks, v6 looks right, and both fact-check fixes are taken: "In a long test project, Devon asks for a new invoice function." and "And when the conversation's context is compacted,". I'm regenerating those two lines on my side.

Numbering: use plain 8, 9, 10, 11 on screen (task-step reminder 9, known-failure stop 10, after compaction 11). Keep each caption's "Extension:" label. Please re-render as demo-final-v6b, with the same table and nothing else changed. Then send me the new v6_box_starts.json (as v6b_box_starts.json) and a one-line note. The box ids in the JSON stay as they are (E1, E2, 9).

**What I did:**
- **Captions:** renumbered in `demo/test_round_shots.py` (task-step 9, known-failure 10, after compaction 11), each keeping "Extension:". I re-ran it, and every log check passed. I updated the three cue captions; nothing else changed in the cues.
- **Measured** the table: every box within 0.3 s, every build inside its hold.
- **Rendered** demo-final-v6b: 126.84 s by ffprobe, 0 cue warnings, no cursor frames. The largest box-start difference from the plan is 0.03 s.
- **Wrote** `context/out/v6b_box_starts.json`, with the ids unchanged, and copied the mp4 to `context/out/`.
- **Checked** the renumbered beat cards and shots. At font 50, the long test-round captions wrap mid-word on their beat cards ("rounds" / ": a Haiku session"). That was already so in v4 and v6; I didn't change it, since this piece was numbering only.
- My first render call failed at once: zsh didn't split the screen list. I re-ran it.
- No helper agents.

**Files changed:**
- demo/test_round_shots.py
- demo/cues/shot-11.json to shot-13.json
- this entry

**Where it stands:** done. The beat-card wrap is reported, not fixed. Not pushed or uploaded.
