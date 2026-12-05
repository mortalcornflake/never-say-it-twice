**Their words:**

> ⟪sent by AIMe, Aaron's assistant⟫ After the README edit: the final video recording, approved now that the plugin is final. One take on the final-gate plugin, from the demo/ tape and scripts.
> [pasted: about 10 lines: ordinary wording in the person's turns, report a shot that doesn't come out rather than re-wording; captions, no narration, about 2:50 with slack; the end card and install line; keep the inherited PATH, nothing personal visible, neutral prompt and hostname, a fake token; output context/out/demo-final.mp4; report length, shots, failures and cost, then stop]

> ⟪sent by AIMe, Aaron's assistant⟫ After the video take finishes, pre-submit fixes from a fresh final review (READY WITH FIXES). Unit tests first, using its exact reproductions. These are safety, secret and hard-requirement fixes, not a new improvement cycle.
> [pasted: eight items, about 35 lines: (1) path traversal via retire ids; (2) the sweep limited to the plugin's own files; (3) secrets: .env inline comments, prose forms, vendor patterns, quoted JSON keys; (4) the once-per-project CLAUDE.md question must not block a Stop; (5) read the transcript lazily; (6) empty stdin quiet, the off line once per session; (7) README install form, what it touches, score contradictions, L2-until, "at most one extra turn", also in the draft; (8) confirm the repo contents; then ./run-tests --free, a short regression, report, stop]

> ⟪sent by AIMe, Aaron's assistant⟫ A change of order, decided upstream:
> [pasted: about 8 lines: stop the video take and keep no partial output, it's recorded after the review fixes on the published commit; then the review fixes 1-8; then the regression in two parts, plugin only, Sonnet judge, 1 try: L1+L2 with Haiku sessions, and L1+L2 with Sonnet sessions reported on its own with per-try cost and time; report both, then stop]

> ⟪sent by AIMe, Aaron's assistant⟫ Approved upstream for after the fixes and the Haiku and Sonnet regressions: an Opus-session run.
> [pasted: about 8 lines: --model opus, Sonnet judge, 1 try; plugin on L1, L2, L3; plain Claude on L2, L3; the default Opus effort found offline (help, docs or env), set explicitly and recorded, else medium; report beside the Sonnet line with each miss labelled and the actual cost against about $13.5; then stop before the video]

**What I did:**
- **The video take:** I updated `demo/` for ordinary wording, the history path and a clean shell with the inherited PATH, and started the take. It finished (88.7 s) just before the stop order. I then deleted the mp4, `demo/out` and `demo/runs`, keeping no output.
- **The review fixes**, with 14 tests written first from the reproductions (12 failed):
  - checked record paths everywhere an id becomes a path;
  - the sweep limited to the plugin's files;
  - the secret fixes;
  - the CLAUDE.md question as context only;
  - the lazy cached transcript;
  - empty-stdin and off-line fixes.

  Three older tests were updated to the new behaviour. Design rules 29–31 added.
- **README.md factual fixes** committed: the install form with a TODO, what it touches, scores, L2-until, the extra turn. The same fixes went into the draft. I found that "never edits your CLAUDE.md lines" was also untrue (it blanks real secrets there) and corrected it.
- **Repo contents:** confirmed. `./run-tests --free` all green (345 unit tests).
- **The regressions** (c551ae3, plugin, Sonnet judge, 1 try): Haiku sessions 20/20 ($0.88); Sonnet sessions 19/20 ($4.66; L1-learn the model).
- **The default Opus effort:** found offline in the Claude Code 2.1.337 binary's bundled model table: `claude-opus-5-5` has `default_effort: "medium"`. I added `--effort` to the driver (recorded in the scorecard) and ran Opus at medium:
  - plugin 19/21 (L1 12/12, L2 7/8, L3 0/1);
  - plain Claude 1/9.
- **Opus misses:** L2-billing is the judge. L3 is a plugin over-block: the task-step reminder stopped a command that itself runs the rule's step. Not fixed; I stopped as asked.
- **Cost:** $34.26 for the Opus runs against the $13.5 estimate (Opus L3 tries alone $17.46).
- I wrote the report to `~/hackathon/context/out/2026-12-05-1708_presubmit-and-models.md`.
- No helper agents were used.

**Files changed:**
- `solution/scripts/`: `ledger.py`, `redact.py`, `on_stop.py`, `on_prompt.py`, `before_tool.py`, `turn.py`.
- `tests/unit/test_presubmit.py` (new), `test_g5.py`, `test_redact.py`.
- `tests/run.py`, `tests/driver/session.py`, `tests/driver/scorecard.py`.
- `demo/record.py`, `demo/demo.tape`, `demo/make.sh`.
- `docs/DECISIONS.md`, `README.md`.
- `tests/results/` (four rounds).
- This entry.
- Outside the repo: `context/out/README_DRAFT_v2.md`.

**Where it stands:** Stopped before the video, as asked. A candidate fix is waiting for their decision: a command that itself runs a task rule's steps shouldn't be stopped. This entry is uncommitted.
