# Video v5, plan P: measured 2:58.8, not rendered

**Their words:** [pasted: a message sent by AIMe, Aaron's assistant, about 12 lines. Aaron's call (6 Dec 05:35 UTC), verbatim: "go P then and let's see how it comes together. Just keep tabs on what's missing so we can put it back in if we're able to steal back some time with refinements." Plan P: drop the task-step reminder and known-failure stop shots and renumber; box only the "never edit it by hand" and "just this once" lines of shot 6's prompt, and only the correction line of shot 5's; merge "broken: 1" into shot 6's first box, and shots 1 and 5's box pairs where they're adjacent and the merge adds no words; measure, then render only if 2:58 or under, otherwise stop and report; a "Cut for time" section; don't edit the README]

**What I did:**
- **Dropped shots:** I took the two shots and their beats out of the screen list. They stay in `shots.json` and the cue files.
- **Renumbered:** the after-compaction shot is now on screen as 9, set in `demo/test_round_shots.py`. I re-ran that script, and every log check passed.
- **`prompt_lines`:** I added this cue field so a shot boxes only some of the person's lines, wired into `show.py` and `cue_holds.py`.
  - Shot 6 boxes the "never edit it by hand" and "just this once" lines.
  - Shot 5 boxes only the first line: it names the wrong CLAUDE.md line and gives the new first step.
- **Merges:** I merged "broken: 1" into shot 6's first box.
  - I didn't merge shots 1 and 5's box pairs: their lines aren't adjacent on screen.
- **Measured:** the table comes to 2:58.8, 0.8 s over. The offline cue check finds 0 unmatched lines.
- **Stopped:** I didn't render.
- **Report:** `context/out/2026-12-06-0537_video-v5-table-P.md` has the table, the changed holds, ways to close the 0.8 s, and the "Cut for time" section.
- No helper agents. I didn't touch the README.

**Files changed:**
- demo/show.py
- demo/cue_holds.py
- demo/test_round_shots.py
- demo/cues/shot-01.json to shot-13.json (rewritten by cue_holds; shots 6, 7 and 13 changed)
- this entry

**Where it stands:** blocked, waiting for a go on the last 0.8 s. My pick is to merge shots 1 and 5's non-adjacent box pairs, for 2:57.8. Nothing rendered, pushed or uploaded.
