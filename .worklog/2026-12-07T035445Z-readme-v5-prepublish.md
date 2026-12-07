# README v5 and pre-publish checks

**Their words:**
[pasted: AIMe's brief for the README v5 step, about 25 lines: replace README.md with context/README_v5.md, fill the two `<run>` placeholders for cases 9 and 10 from the shots' subtitles, leave `<YouTube link>`, fact-check "The demo video" and the Extensions "In the video" column against the v8b cut, check every relative link and path; bring any committed video script to the v8b cut; run `./run-tests --free`, `./check` and a secret scan over the tree and full history; commit locally, don't push; report to context/out.]

**What I did:**
- I replaced README.md with the v5 draft and filled the two run placeholders from the test-round shots' subtitles in demo/runs/shots.json (the cue files in demo/cues/ carry only the card subtitle, with no run): case 9 is run 2026-12-05T114228Z, session 2; case 10 is run 2026-12-05T152119Z, session 2, as the draft said.
- I checked the demo section and Extensions table against the v8b shots, cues and narration table: case numbers, titles, models (Opus medium for 1–7, claude-haiku-5-5 for 8–11), denials (none in 1–7, one each in 8–10, the compact hook in 11), auto memory off, 2:55 (175.24 s). I found nothing else to change.
- I checked every link and path the README names: all exist, as do the run folders and the commits 42829af and 57e3823.
- No video script is committed under demo/ or docs/, so I skipped that step.
- `./run-tests --free`: 363 unit tests OK, check-tests ALL OK, false-positive suite 0 of 52 false positives and 24 of 24 hits, ./check All good. `./check`: all PASS (594 files, 71 worklog entries before this one).
- gitleaks isn't installed. I ran ./check's own secret patterns over all 1290 blobs in the history (244 commits), the commit messages and every file name ever committed: 0 hits.
- I committed locally. Nothing was pushed.

**Files changed:** README.md, this entry.

**Where it stands:** Done. The YouTube link is still to be filled, as asked.
