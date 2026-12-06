# Video v8: spoken case titles and a summary card

**Their words:** [pasted: a brief sent by AIMe, Aaron's assistant, about 40 lines, for v8, one render at 1.0x from context/NARRATION_TIMING_v8.json (planned 2:55.2). Aaron's note, verbatim: "We could have short versions of the case titles spoken if we also bump up the case title slides time a bit. I need judgement applied here. We have some spare time to work with and should pack it with value, wether it's something else we want to add or just quality of life improvements we should make the highest value video possible". The asks: card holds from each "<n>.num" row; card titles 5, 8 and 11 reworded; cards 8–11 show the title and one short caption, with the case name and run id kept visible in the shot; a new summary card "Where each job is shown" with eight rows, fact-checked against the shots; same gate; return the mp4, v8_box_starts.json, stills of the summary card and cards 5 and 8, and a short report. Don't touch the README; don't push or upload.]

**What I did:**
- **Cue files:** I copied the v8 table into `demo/cues/`. I let a cue file carry a card's own wording (`card`, set from `CARDS` in `demo/narration_cues.py`), and wrote the cues from v8.
- **Card wording:** cards 5, 8 and 11 reworded. Cards 8–11 carry the short test-round caption; I also dropped the "(from the test rounds…)" tail from the titles of cards 9 and 10.
- **Summary card:** I added it (`demo/cues/summary.json`, `show.py sum`, a `sum` screen in `make_segments.py` at font 42), and taught `screen_table.py` and `box_starts.py` about it.
- **Fact-check:** I checked the summary mapping against the shots. All rows hold. I changed the Extensions row to 3, 4, 5, 6, 9, 10, 11, because shots 4 and 6 are labelled "Extension:" on screen.
- **Table check:** within 0.04 s, every build inside its hold.
- **Render:** 175.24 s, 0 cue warnings, no cursor frames.
- **Measurement:** every box, card and sum start within 0.04 s.
  - `box_starts.py` first failed to split the summary card from the end card. I fixed it to split on whole-frame changes, then re-measured.
- **Frames:** I checked the stills and a shot 8 frame; the case name and run id show in the shot's subtitle.
- **Outputs:** in context/out, the mp4, `v8_box_starts.json`, three stills and the report.
- No helper agents.

**Files changed:**
- demo/show.py
- demo/make_segments.py
- demo/screen_table.py
- demo/box_starts.py
- demo/narration_cues.py
- demo/cues/narration_timing_v8.json (new)
- demo/cues/summary.json (new)
- demo/cues/title.json
- demo/cues/shot-01.json to shot-13.json
- this entry

**Where it stands:** done; waiting for them on the Extensions row change and on whether the bar captions should match the new card titles. Not pushed or uploaded; README untouched.
