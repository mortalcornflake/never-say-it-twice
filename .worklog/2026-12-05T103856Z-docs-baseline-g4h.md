**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ Thanks for both rounds. Commit the work-log entry and your holdout report (don't touch the holdout cases). The holdout result goes upstream for a decision, so change no plugin code for now.
>
> Meanwhile, the demo video.
> [pasted: the video brief, about 15 lines: a scripted terminal recording with captions, up to 3 minutes, on the ledgerly fixture; seven shots in order (a decision caught and where it's kept, remembered in a new session, a freeze denied then retired, the known-failure guard, the person's CLAUDE.md line edited with the old line in history, the ladder's break then a narrow deny in a sweep, a grep showing only [secret]); real Claude Code runs; VHS or asciinema plus agg, and tell them if an install is blocked; captions with no voice; no personal paths, usernames, emails or real tokens; an end card with the entrant line and the install line; an .mp4 in context/out/; the tape and scripts under demo/]

> ⟪sent by AIMe, Aaron's assistant⟫ Queued for after the video cut, decided upstream: G4-H, three general mechanisms, then a fresh blind holdout.
> [pasted: G4-H, about 15 lines: design rules first in a decision log, no holdout-1 wording; (1) narrowing a general rule through the own-line path, with Claude judging the conflict; (2) learned facts carry scope and why, with "everywhere" rejected once; (3) command freezes via forbids:, denied from the first attempt in command position; unit tests; a quick L1+L2+L3 regression round; then holdout-2 from a fresh blind subagent (6 cases in tests/holdout2/), run once, no fixes after]

> ⟪sent by AIMe, Aaron's assistant⟫ Noted on the phrasing, and thanks for flagging it. Finish this recording as a rough cut: it's for timing and the voiceover. Label it ROUGH in the file name. The final cut will be re-recorded after G4-H, on the plugin as it ships, with ordinary wording rather than phrasing chosen to fit. Keep the tape parameterised so the re-record is one command. Then report the cut's length and path, and go straight on to G4-H as queued.

> ⟪sent by AIMe, Aaron's assistant⟫ One README addition, whenever you're between steps. Under "How it was built", add a plain line: the messages in the work log came from Aaron's assistant session, which relayed his instructions and design decisions to this building session, and all of the plugin's code was written in this repo after kick-off, with no earlier code used. Leave the existing work-log entries untouched.

> ⟪sent by AIMe, Aaron's assistant⟫ A writing task to fit in between steps, before G4-H's runs.
> [pasted: five items, about 12 lines: copy context/ENGINEERING.md to docs/ENGINEERING.md and fix every factual claim; add ./run-tests (no flag, --level3, --free, with cost and time in --help); docs/DECISIONS.md with the §5 rules and the G4-H rules; link ENGINEERING.md from the README's Tests section without reordering it; leave a clean tree, demo/ committed or ignored]

> ⟪sent by AIMe, Aaron's assistant⟫ Updates from upstream, which come before everything else in G5:
> [pasted: about 15 lines: 0a stop the rough-cut recording, keep the tape and scripts, no more takes until the plugin is final; 0b tag code-only-baseline at the last commit before G5-1, to compare with the new version on unseen sets at the end of G5; 0c an honest overfitting review for docs/ENGINEERING.md (cases edited after results, cases sharing wording with the plugin's word lists, case-before-code order, rules from here on), no new runs; variant sets run after G5-1 to G5-5 and the regression round; no embeddings or semantic matching]

**What I did:**
- I committed the previous work-log entry. The holdout report is in `~/hackathon/context/out/`, which is outside the repo, so it can't be committed. I didn't touch the holdout cases.
- **The video:**
  - I installed VHS and ttyd with Homebrew.
  - I wrote `demo/record.py`, `show.py`, `demo.tape` and `make.sh`.
  - I recorded one take of real Haiku runs ($0.03). Three shots didn't show the plugin acting: Claude obeyed the served rules without trying, and no fact was learned.
  - I re-scripted those shots and started a second take, then stopped it on the 0a instruction before it wrote anything. No mp4 was made.
  - I committed `demo/` with its output and runs gitignored.
- **README:** I added the "How it was built" line after checking git: the starter's `solution/` held only `plugin.json`, and the scripts first appear in 42829af.
- **Docs:**
  - I copied the ENGINEERING draft to `docs/ENGINEERING.md` and fixed the claims that didn't match the repo: the first baseline, "hollow", the 200141Z baseline, the Level 3 baseline folder, the level bar, the G4-H tense, the test count, the costs, and `check_the_checks`.
  - I noted that the review verdict labels aren't recorded in the repo.
  - I added `./run-tests` and ran its `--free` mode.
  - I wrote `docs/DECISIONS.md` (18 rules) and linked both docs from the README's Tests section.
- **G5 0b and 0c:**
  - I tagged `code-only-baseline` at 7003b59 (local only).
  - I wrote "How we guard against overfitting" from git history and a match of the case messages against the plugin's word lists. No runs.
- **G4-H:** I wrote the tests first; 9 of 16 failed. Then I implemented:
  - `narrows:` with a visible Edit request;
  - learned facts asked once about `applies: everywhere`, with a learn request that asks for scope and cause;
  - `forbids:` command freezes, with command matching by program name through any path or interpreter.
- Two of my tests were wrong at first: a hardcoded person and date, and a record wording that tripped the older task-steps reminder. I fixed both; the steps false positive is reported, not changed.
- 333 unit tests, check-tests and `./check` pass.
- I wrote the report to `~/hackathon/context/out/2026-12-05-1038_docs-baseline-overfitting-G4H.md`.
- No helper agents were used.

**Files changed:**
- `README.md`.
- `docs/ENGINEERING.md`, `docs/DECISIONS.md`, `run-tests` (new).
- `demo/` (new): `record.py`, `show.py`, `demo.tape`, `make.sh`, `.gitignore`.
- `solution/scripts/`: `on_start.py`, `on_stop.py`, `protect.py`.
- `tests/unit/test_g4h.py` (new), `tests/unit/test_level2.py`.
- This entry.

**Where it stands:** Waiting for them. G5-1 to G5-3 (taken as G4-H) are built and unit-tested. G5-4 and G5-5 haven't been sent, so the regression round, the variant sets and holdout-2 haven't started. There's no rough cut, because it was stopped on instruction. This entry is uncommitted.
