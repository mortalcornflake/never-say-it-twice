# Video v7: two renders, x1.1 and x1.0

**Their words:** [pasted: a brief sent by AIMe, Aaron's assistant, about 25 lines, for v7: two renders from two narration tables (context/NARRATION_TIMING_x1.1.json → demo-final-v7-x1.1, planned 2:27.4, 1.5 s cards; context/NARRATION_TIMING_x1.0.json → demo-final-v7-x1.0, planned 2:38.5, 1.6 s cards). New in the tables: a "<n>.num" beat-card row per case, +0.7 s on each case's last box, the title length in the "title" row. Fold in two fixes: shot 10's pass box takes the wrapped "failed." line; beat cards wrap long captions at word boundaries. Same gate: render only if every box is within 0.3 s, otherwise send the differences. Return both mp4s, both box-starts JSONs with the num cards, a short report. Don't touch the README; don't push or upload.]

**What I did:**
- **Tables and cues:** I copied both tables into `demo/cues/`. I gave `demo/narration_cues.py` a `--table` option, made it set each case's beat-card hold from its "<n>.num" row, and added the "failed." line to the pass box.
- **Beat cards:** I made them wrap captions and subtitles at word boundaries, with no breaks at hyphens.
- **Measurement:** I pointed `demo/screen_table.py` at the table named in `demo/cues/title.json`. I wrote `demo/box_starts.py` to read every box start, number cards included, from the rendered frames.
- **Renders:** for each table I wrote the cues, measured the table (all within 0.04 s), rendered and measured the result.
  - x1.1: 147.44 s, worst box difference 0.03 s.
  - x1.0: 158.56 s, worst 0.04 s.
  - 0 cue warnings and no cursor frames in either.
- **Frame check:** I looked at the title, number cards (including the long ones), the new pass box and the end card.
- **Cue files:** I left them written for x1.1.
- **Outputs and report:** I wrote the two box-starts files and `context/out/2026-12-06-0650_video-v7.md`, and copied both mp4s to `context/out/`.
- No helper agents.

**Files changed:**
- demo/show.py
- demo/narration_cues.py
- demo/screen_table.py
- demo/box_starts.py (new)
- demo/cues/narration_timing_x1.1.json and narration_timing_x1.0.json (new)
- demo/cues/shot-01.json to shot-13.json
- demo/cues/title.json
- this entry

**Where it stands:** done. Not pushed or uploaded; README untouched.
