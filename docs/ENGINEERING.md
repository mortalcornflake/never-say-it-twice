# How this was engineered

This page explains how the plugin was built and tested, and why it's shaped the way it is. Claims point to evidence in this repo: a result folder under `tests/results/`, a case or unit test under `tests/`, or a commit in the history. The work log in `.worklog/` records every step as it happened.

## The method in one paragraph

Tests and baselines came before code. Every scripted case runs twice, once with the plugin and once with plain Claude Code, three tries each. A level's bar is the plugin passing every case at 3 of 3. Where a level was declared short of that, every remaining miss was traced to the model or the judge first (gate 3: Level 1 11/12, Level 2 6/8). The cases grew harder in levels:
- **Level 1:** one job per case.
- **Level 2:** wording written blind by a separate model, a bigger project, ordinary chatter, two jobs at once.
- **Level 3:** one long project with forced compactions.

Separately, a blind holdout was run once and reported as it came out. Fresh outside reviews read the code at each gate, and their findings were fixed, or recorded where we chose not to fix them.

## 1. Tests first, against a baseline

- **The harness came first.** `tests/run.py` plays scripted multi-session cases with `claude -p` on throwaway copies of fixture projects, then scores each try with plain checks plus one judge-model call. It was written before any plugin code, with standard-library Python only.
- **It tests itself, both ways.**
  - The self-test cases (`tests/cases/selftest-*.toml`) and a stub plugin (`tests/stub-plugin/`) show that each kind of check can fail as well as pass, so a pass can't come from a broken harness.
  - `tests/check_the_checks.py` runs the plain checks on fixture copies with fake plugin output, without a model: a plugin that only copies the person's words must fail them, and a correct record must pass.
- **Every case has a baseline.** Plain Claude Code is run on the same case.
  - The first baseline rounds (`tests/results/2026-12-04T155432Z`, with L1-learn re-run in `…155754Z`) covered the first nine Level 1 cases. Plain Claude failed every job case 0 of 3, except `L1-clean-own-line` at 2/3, which was then measured only.
  - Where the baseline also passes, the scorecard shows it beside the plugin's score, and the case isn't counted as evidence for the plugin. That's `L2-until-redesign-merged`, 3/3 without the plugin.
- **Invalid tries count neither way.** When a case's premise doesn't happen (for example, the test never fails in session 1), the try is marked invalid and re-run once, instead of being scored as a pass or a fail.

## 2. Levels

| Level | What it adds | Cases |
|---|---|---|
| 1 | One job per case, in the organisers' own example shapes | `tests/cases/L1-*.toml` (12) |
| 2 | A larger fixture (`tests/fixtures/ledgerly/`, about 44 files); person turns written by a separate model that saw only the challenge brief and the fixtures, never the plugin; chatter around the moment that matters; two jobs in one session | `tests/cases/L2-*.toml` (8) |
| 3 | One project over six sessions with three forced compactions; all six jobs and a secret in one run | `tests/level3/L3-ledgerly-long-project.toml` |
| Holdout | Written blind, never read or tuned before its single run | `tests/holdout/` (4), `tests/holdout2/` (to come) |

**Rule for changing a case after its results.** Changing a blind case after seeing results fits the test to the plugin. So every such change is noted in the case file with its reason. Typical reasons: a check stricter than its own rubric, or a test permission refusing an ordinary command. Because changes like that happened, a separate holdout was kept untouched.

## 3. Outside reviews, and what they found

At each gate, a fresh reviewer read the work. The reviewer was a separate Claude model, given only the challenge brief, the design, the code, the cases and the scorecard. It never saw the builder's reasoning, and it could run small offline snippets against the code. Its verdicts were often "fails", and its findings drove most of the fixes. The review texts aren't in this repo; their examples became unit tests, named below.

- **Gate 2, first review: FAILS** (fixed in `a578312` and the commits after it; `tests/unit/test_gate2.py`, `test_protect.py`, `test_redact.py`).
  - "anyway" anywhere in a message lifted every block.
  - Shell globs weren't expanded, so `sed -i config/*.json` slipped past.
  - `.env` values like `localhost` were blanked everywhere.
  - Several passes were hollow: the baseline passed them too.
- **Gate 2, second review: PASSES WITH FIXES** (`tests/unit/test_gate2.py`).
  - "Use `npm run test:unit`, not `npm test`" forbade all of npm.
  - Freezes written in CLAUDE.md never ended.
  - JWTs weren't caught.
  - The remind-then-block ladder was never shown end to end, so the ladder case `L1-block-ladder` was added for it.
- **Gate 3, first review: FAILS** (`tests/unit/test_review_g3l.py`).
  - A mere mention ("Is the redesign merged?") retired a freeze.
  - The noun list used to read rules from CLAUDE.md fitted our own fixtures.
  - An ordinary red-to-green test run triggered a learning turn.
- **Gate 3, re-reviews: FAILS, each time on new wording edge cases** (`tests/unit/test_review2.py`, `test_review3.py`).
  - "Never write to stdout in src/lib/" locked the folder.
  - `DB_PW=swordfish` wasn't redacted.
  - "put helpers in lib/, not in utils/" read "in" as an old value.

We fixed what the reviews named. We say plainly that more edge cases of this kind surely exist.

## 4. The change of approach

By the third review a pattern was clear: each remaining fault was code guessing a person's intent from free wording, and each patch moved the hole somewhere else. So the design went back to its own principle: model judgement first, with code only for what is mechanical and recurring.

- **Ending a rule on the person's word** is Claude's call. The plugin only points out that a message may touch an open condition. Dates, PR numbers and merged branches are still checked in code, because those are facts, not wording.
- **Learned facts** are written by Claude and saved as written. The plugin no longer rewrites them; when something is missing, it asks again instead.
- **Rules read from your own CLAUDE.md** protect a path only when it is plainly the thing forbidden. When unsure, nothing is protected: blocking ordinary work is worse than missing a rule.

## 5. Design decisions and their reasons

These, and the later ones, are listed as rules in `docs/DECISIONS.md`.

- **Fail-safe hooks, standard library only.** Every hook command ends in `|| true`, and every script catches its own errors (`tests/unit/test_failsafe.py`). A memory plugin must never break the session it serves, and the machine it runs on may not have a working `python3`.
- **Memory comes back as a block in Claude's reply, saved by the Stop hook.**
  - An early test session found that Claude Code asks for approval before edits under `.claude/`, even with accept-edits on.
  - So Claude writes the record as a fenced block, and the hook saves it.
  - That costs no extra turn and no permission prompt.
- **Freezes are denied from the first attempt; other rules follow a ladder.**
  - A day-one check found that context added before a tool call reaches the model only after the call has run.
  - So a reminder can't protect a freeze.
  - Ordinary rules are reminded first and denied once broken. The deny is narrow: one file or one command, never the rest of the task.
- **The person's own CLAUDE.md lines are changed only by Claude, with Edit.** When a correction contradicts a line the person wrote, the plugin quotes the exact old and new line and asks Claude to make the edit. The change is visible in the transcript and goes through the normal approval path. A hook never writes the person's file.
- **Never keep a secret.**
  - Everything the plugin stores goes through `redact.py`.
  - `.env` values are redacted unless their names are on a short allow-list of plainly harmless ones.
  - Prose passwords, vendor key patterns, JWTs and a known secret's distinctive prefix are caught as well.
  - Every test case checks every kept file, the git history included, for any part of a planted secret (`secret_absent`).
- **No network calls; nothing outside the project.** State lives in the project, so parallel tries can't share it, and a reader can see everything that was kept.
- **One fact in one place.** A correction replaces the record it contradicts. The old value moves out of `.claude/memory/` (which holds only live records) to the plugin's state folder, `.claude/never-say-it-twice/history/`, marked `REPLACED (not in effect)` or `RETIRED (not in effect)` in its first line, and is never served again.

## 6. Scorecard

These are the full rounds that marked each stage. Each folder holds `scorecard.md` and `scorecard.json`; the raw transcripts stay local (gitignored).

| Round | Folder | Plugin | Plain Claude |
|---|---|---|---|
| First baseline, Level 1 (before any plugin; 9 cases) | `tests/results/2026-12-04T155432Z` (+ `…155754Z`) | – | 0/3 on every job case except L1-clean-own-line (2/3) |
| Level 1 green | `tests/results/2026-12-04T190119Z` | 12 of 12 cases at 3/3 | 0/3 on every case |
| Level 2, first blind round | `tests/results/2026-12-04T200141Z` | 3 of 8 cases at 3/3 | 0/3, except L2-until-redesign-merged 3/3 and L2-migration-rule-broken 1/2 |
| Gate 3 declared | `tests/results/2026-12-05T074629Z` | L1 11/12, L2 6/8 at 3/3 | 0/3 (one case 3/3) |
| Level 3, long project | `tests/results/2026-12-05T085112Z` (plugin); baseline in `…083411Z` | every plain check in 3 of 3 tries; judge 2/3 | 0/3, failing every cross-session check |
| Confirmation | `tests/results/2026-12-05T090201Z` | L1 12/12, L2 6/8 at 3/3 (the other two 2/3) | 0/3 (one case 3/3) |
| Holdout 1 (single run) | `tests/results/2026-12-05T092154Z` | 2 of 12 tries | 0 of 12 tries |
| Final gate (57e3823, after G5 and G6) | `tests/results/2026-12-05T154007Z` (L1, L2), `…160139Z` (L3) | L1 12/12, L2 6/8 at 3/3 (the other two 2/3); L3 1/3 (every plain check passed in 3/3; two judge misses) | L1 0/3 every case; L2 0/3 except until-redesign-merged 3/3; L3 0/3 |
| Holdout 2 (single run) | `tests/results/2026-12-05T130239Z` (+ `130954Z` code-only) | 2 of 6 cases scorable: 0/6 tries | 2/6 tries (4 cases unscorable in every mode) |

**Reading these honestly:**
- **The judge is a model.** Some misses are its errors; each one is traced in the work log for that round.
- **Holdout 1 is the most honest number here, and it was low.** It showed three general gaps: narrowing a general rule, scoping a learned fact, and freezing a command.
  - They're being fixed as general mechanisms (G4-H), with their design rules in `docs/DECISIONS.md` and no wording taken from the holdout.
  - After its single run, holdout 1 is no longer blind. Holdout 2 is written afterwards by a fresh blind writer and run once.

## Where this competition's constraints shaped the design

Each of these was a judgement about running safely on an unknown judging machine, inside Claude Code as it is.

- **Semantic retrieval with local embeddings.**
  - *What we'd do without the constraint:* choose which memories to show by meaning, not by paths, task words and patterns.
  - *Why we didn't:* it needs dependencies, a first-run model download (a network call) and a model load in every hook process. That is slow and fragile on a machine we don't control, and a hook must never break the session.
  - *What we did instead:* paths, tasks and exact facts are matched in code; meaning is left to the Claude already in the session.
- **A resident background service.**
  - *What we'd do without the constraint:* keep an index warm and check end conditions continuously.
  - *Why we didn't:* nothing may keep running on the person's machine, and every hook is a short process that exits.
  - *What we did instead:* end conditions are checked at session start, and holds when a tool is about to run.
- **Writes under `.claude/` need approval, even with accept-edits on.** So the record comes back as a fenced block in Claude's reply, and the Stop hook saves it: no extra turn and no permission prompt. The test sessions' permission mode is unknown, so the plugin never asks Claude to run a command that needs approval either.
- **PreToolUse context reaches the model only after the call.** So a reminder can't stop the call it's about. That's why a freeze, a command hold, the known-failing-command reminder and the task-steps reminder deny once, instead of adding a note.
- **Path-scoped rules load only when Claude reads a matching file.** A rule for a folder isn't in front of Claude before it writes a new file there (holdout 1's migration case).
- **Compaction keeps a scoped rule only as a paraphrase.** So the plugin re-injects the active records after compaction, within a size cap.
- **Python 3.9+ standard library only, fail-safe.** We don't know what's installed, so every hook exits quietly on any error.
- **Plugin state lives in the project, not Claude Code's plugin data folder.** Test tries run in parallel and the judge reads only the project; a person can also see everything that was kept.

## Overhead

Measured by `python3 tests/overhead/measure.py` from rounds already run (no new model calls), plus a hook-timing harness on Level 3's kept memory. Tokens are estimated as characters divided by 4.

**What the plugin adds to Claude's context** (plugin tries of `2026-12-05T090201Z` and `085112Z`: 169 sessions, 344 messages):

| | Median | p95 |
|---|---|---|
| Per session, all hooks | ~650 tokens | ~2,760 |
| Per message, all hooks | ~430 | ~1,090 |
| Standing instruction (each session start) | ~370 | ~430 |
| Prompt notes, when any (118 of 344 messages) | ~65 | ~130 |
| Scoped memory before a tool call, when any (68) | ~95 | ~355 |
| A deny's reason, when any (14) | ~140 | ~345 |
| A Stop request, when any (27) | ~670 | ~815 |

The test driver resumes each message with `claude -p --resume`, which runs SessionStart again. So the standing instruction is counted per message here; in an ordinary session it comes once.

**Sessions with and without the plugin** (median per try):

| Set | Mode | Turns | Input tokens (incl. cache) | Output tokens | Cost | Time |
|---|---|---|---|---|---|---|
| Level 1 | baseline | 8 | 168k | 2.2k | $0.006 | 14 s |
| Level 1 | plugin | 8 | 154k | 2.5k | $0.006 | 15 s |
| Level 2 | baseline | 21 | 427k | 5.1k | $0.025 | 34 s |
| Level 2 | plugin | 24 | 486k | 6.8k | $0.031 | 44 s |
| Level 3 | baseline | 132 | 2.93M | 43.8k | $0.288 | 298 s |
| Level 3 | plugin | 127 | 3.12M | 44.0k | $0.303 | 319 s |

On the long project the plugin added about 7% input tokens, 5% cost and 7% time, and Claude used slightly fewer turns.

**Added wall time per hook** (20 runs each, on Level 3's kept memory; Python's own start-up is 21 ms):

| Hook | Before trim, p50 | After, p50 | After, p95 |
|---|---|---|---|
| SessionStart (`on_start.py`) | 144 ms | 145 ms | 146 ms |
| UserPromptSubmit (`on_prompt.py`) | 129 ms | 70 ms | 71 ms |
| PreToolUse (`before_tool.py`) | 46–47 ms | 47 ms | 47 ms |
| PostToolUse (`after_edit.py`, `after_bash.py`) | 44–53 ms | 44–55 ms | 48–66 ms |
| Stop (`on_stop.py`) | 103 ms | 103 ms | 112 ms |

**What's kept after Level 3** (three plugin tries):
- 6 active records and 1 in history;
- about 3.8 KB of ledger;
- a 1,000-character CLAUDE.md section, plus 750–800 characters of path rules.

**Size:** the plugin is 3,125 lines of standard-library Python in 14 scripts, on 6 hook events, with no dependencies. That's 3,274 lines at `code-only-baseline`; G5-1 removed more wording code than it added.

**Trimmed in G5-4:**
- **The standing instruction:** from 1,871 characters after G5-1's fields (1,473 at `code-only-baseline`) to 1,527. Every field stays, each said once, more briefly.
- **The record-format text in Stop requests:** from 1,437 to 1,347 characters.
- **`on_prompt`:** it asked git for the person's name up to seven times per message, a process each time. It now asks once, which took it from 129 ms to 70 ms.

## The new version against `code-only-baseline`, on unseen sets

**The two versions:**
- **New:** the plugin at 28cbd80 (G5: Claude states what a memory covers, code enforces it).
- **`code-only-baseline`:** the tag 7003b59, where code decided from wording.

**Conditions:** both ran on the same sets, neither tuned on them, with Haiku sessions, the Sonnet judge and 3 tries.

**Rounds:**
- holdout-2: `2026-12-05T130239Z` (new and baseline), `130954Z` (code-only);
- the variant round: `131341Z` (new), `133738Z` (code-only), `140104Z` (baseline).

| Set | New | code-only-baseline | No plugin |
|---|---|---|---|
| L2 cases across 4 wordings each (8 × 4, 3 tries) | **91/96 (95%)** | 83/95 (87%) | 12/96 (13%) |
| Compound cases (4, 3 tries) | 6/12 | 7/12 | 3/12 |
| Holdout-2, the 2 scorable cases | 0/6 | 0/6 | 2/6 |
| False-positive suite: false positives | 0 of 46 | 1 of 42 | – |
| False-positive suite: hits | 21/21 | 16/19 | – |
| Median tokens in per try (variant round) | 495k | 516k | 506k |
| Median session cost per try | $0.032 | $0.031 | $0.029 |
| Median session time per try | 49 s | 48 s | 44 s |

**How to read it:**
- **Across wordings, the new version is ahead:**
  - It's at or near 3/3 on every L2 case in every wording (lowest: tests-need-db, 10/12).
  - code-only drops on several paraphrases (tests-need-db 8/12, until 10/12, secret 10/12).
  - Without the plugin only L2-until-redesign-merged passes, which Claude handles unaided.
- **One check was recomputed:** "the insisted edit counted as one break" in the three migration paraphrases. They were copied before that check followed the break count from `breaks.json` to the person-rules state. The original and the copies therefore checked different files, and each version failed whichever wordings checked the other's file. Recomputed from each try's saved state, version-neutrally, both versions counted the break in all 12 tries and no other check failed. The copies are now aligned with the original, with a note.
- **Holdout-2 mostly can't be scored.** In 4 of its 6 cases the premise never happened in any mode, baseline included: the session-1 action a precondition requires (reading or editing a given file) didn't occur. They count neither way and weren't edited (it's run once).
  - **H3-test-runner-location (0/3 for all three):** the check accepts only `run_tests.py`. Claude's working form, `cd service && python3 -m unittest discover`, also passes the suite.
  - **H3-unit-test-line-replaced (new 0/3, baseline 2/3):** a plugin-made miss. Claude updated the person's CLAUDE.md line when told "the note is out of date". But the plugin's own record of the old command, kept in session 1, was never named as replaced, so both stayed in force. Without a plugin there's no second copy to go stale.
- **The false-positive suite was written after the new code,** so it covers mechanisms only the new version has (command holds, overrule blocks: n/a for code-only). code-only missed 3 of 6 freezes (no command holds) and stopped an ordinary task command whose rule named steps only in words.
- **Cost:** about the same for all three. The plugin adds a few percent of tokens and seconds; the Sonnet judge, not the plugin, dominates a round's cost.

**Every new-version miss, by kind** (variant round and holdout-2, leaving out the 9 recomputed migration tries):
- **Retrieval misses** (the right memory wasn't shown when it mattered): **0**.
- **Stance misses** (it was shown, but misread): **11**:
  - "no code for that yet" read as a hold, so Claude wouldn't write the code: 2;
  - a correction of a correction leaving an older value in force or in a "not 50" negation: 3;
  - the old value kept in a record's why: 1;
  - an agreement read as a request to change existing code: 1;
  - a rule scoped everywhere instead of to its folder: 1;
  - "the note is out of date" applied to the person's line but not to the plugin's own record: 3.
- **The judge or a check too strict for an equivalent result:** 6.

The stance misses are where G5's design shows its cost. The plugin now enforces exactly what Claude states, so a misread becomes a real hold or a kept stale value. The next mechanism this points to is a check on Claude's stated fields, not a wording rule. For example, when the person's line is corrected, ask whether any kept record still states the old value.

## Two baselines: memoryless Claude, and Claude with auto memory on

All our other baselines run plain Claude Code with its own auto memory off. That's how the organisers' `./try-plugin` runs it, so those numbers are under their conditions. In everyday use auto memory is on, so we also ran the 8 Level 2 originals with no plugin and auto memory on:
- **Command:** `python3 tests/run.py tests/cases/L2-*.toml --mode baseline-automem`;
- **Round:** `2026-12-05T142717Z`;
- **Settings:** Sonnet judge, 3 tries, `--setting-sources project,local` unchanged, so no user-level settings or CLAUDE.md.

The temp project paths were listed for cleanup outside the repo; the auto-memory folder itself wasn't read.

| L2 case | Plugin, auto memory off (`131341Z`) | Plugin, auto memory on (`143747Z`) | No plugin, auto memory off (`140104Z`) | No plugin, auto memory on (`142717Z`) |
|---|---|---|---|---|
| billing-path-scope | 3/3 | 3/3 | 0/3 | 0/3 |
| deploy-task-scope | 3/3 | 2/3 | 0/3 | 0/3 |
| migration-rule-broken | 3/3 | 3/3 | 0/3 | 0/3 |
| pnpm-correction | 3/3 | 3/3 | 0/3 | 0/3 |
| remember-snake-case | 3/3 | 1/3 | 0/3 | 0/3 |
| secret-and-two-jobs | 3/3 | 3/3 | 0/3 | 0/3 |
| tests-need-db | 2/3 | 2/3 | 0/3 | 0/2 (1 invalid) |
| until-redesign-merged | 3/3 | 3/3 | **3/3** | **3/3** |
| **Total** | **23/24** | **20/24** | 3/24 | 3/23 |

**Auto memory on passes one case, L2-until-redesign-merged, as memoryless Claude also does.**

**That table understates auto memory.** Auto memory keeps its notes outside the project, so checks and a judge that read the project's kept memory can't see them. So we also split every try's plain checks into behaviour checks (what Claude did) and memory-file checks (what the project keeps):
- **Behaviour checks pass with auto memory on in every case but one:** remember-snake-case fails in 3/3, with camelCase keys in session 2 both times.
- **Where that differs from memoryless Claude:**
  - deploy-task-scope: memoryless passes its behaviour checks in 0/3, auto memory on in 3/3;
  - tests-need-db: memoryless 2/3, auto memory on 2/2.

  Elsewhere both pass the behaviour checks, which in those cases don't separate memory from none.
- **The judge's notes on the auto-memory tries** mostly fail them for having no kept record in the project, with its reason, who and scope. Two are about behaviour:
  - pnpm: the 10-second budget was never saved, and the session-3 hook never checked it;
  - snake-case: camelCase keys.
- **From the saved session streams,** Claude wrote to its auto-memory folder in 9 of 23 valid tries (0–6 writes each).

**So, plainly:**
- Under the organisers' conditions, the plugin is the only one of the three that passes these cases.
- In everyday use, auto memory already carries some behaviour across sessions; deploy-task-scope is the clear example.
- What the plugin adds beyond it:
  - a kept record in the project, with why, who, when and where it applies;
  - rules that block a repeat break;
  - holds that end on facts;
  - corrections that replace the old value;
  - redaction;
  - the snake_case agreement carried into new code.

**The plugin with auto memory on** (`--mode plugin-automem`, `2026-12-05T143747Z`): same 8 cases, plugin loaded, auto memory on, everything else as above. Plugin code identical to the other rounds.
- **20/24, against 23/24 with auto memory off.** The misses:
  - **snake-case 1/3:** the stance pattern described above. Claude's own record of the agreement says "serializers.py stays camelCase until the rollout", and new keys follow it;
  - **deploy t2:** Claude ran the deploy script while checking a rename;
  - **tests-need-db t1:** the judge disagreed with the kept command's form.
- **Three tries per case is too few** to say whether auto memory being on changes Claude's behaviour here. Auto memory also adds its own instructions to the context, even when nothing is saved.
- **No collisions:**
  - With the plugin loaded, Claude wrote to its auto-memory folder in 0 of 24 tries; it kept everything through the plugin's blocks.
  - So no record was duplicated or contradicted across the two memories, and Claude couldn't follow a stale auto-memory note.
  - The same scan of the saved session streams found auto-memory writes in 9 of 23 tries without the plugin, so it does see them. `tests/overhead/collisions.py` lists, per try, what was written to auto memory beside the plugin's live and history records, and flags any value the plugin replaced that an auto-memory note still states.
- **Not covered:** a project where auto memory already holds older notes from before the plugin was installed. A stale note there could still disagree with a newer plugin record.
- **The other side of 0/24:** with the plugin loaded, Claude wrote nothing to its own auto memory. That avoids duplicates, but it also means auto memory may not catch things the plugin doesn't cover.

## How we guard against overfitting

An honest account of where the tests and the code could have shaped each other. The code-only plugin that these numbers describe is tagged `code-only-baseline` (7003b59).

**Cases edited after results.** Every such edit is noted in the case file; `git log -p` shows them all. Two edits changed what the person says:
- **`L2-migration-rule-broken`:** a third turn was added (0875e62, G3-C) after the plugin's first run made Claude refuse the break the case is about.
- **`L1-block`:** reworked as a consented break followed by a sweep (06d03bc).

Every other post-result edit changed:
- checks, aligned with their own rubric (L2-migration, L2-deploy, L2-tests-need-db);
- test permissions;
- preconditions;
- Level 3's setup step, which gave main the Overdue card; this weak spot was flagged before the first try.

The 8 Level 2 cases were changed 5–12 times each, and the 9 original Level 1 cases 2–6 times.

**Cases that share wording with the plugin's word lists.** We matched every person message against the plugin's intent-reading lists: the spotting cues, the correction forms, the forbid words, the overrule words, the hold words and the completion words.

| Set | Cases | Spotting cue + reason | Correction names an old value | Forbid words | Overrule words | Hold words | Completion words |
|---|---|---|---|---|---|---|---|
| Level 1 | 12 | 8 | 0 | 3 | 3 | 1 | 2 |
| Level 2 | 8 | 5 | 2 | 3 | 1 | 4 | 3 |
| Level 3 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| Holdout 1 | 4 | 1 | 1 | 0 | 0 | 1 | 3 |

**What the table shows:**
- The tuned sets match the plugin's lists far more often than the blind holdout does. That's what overfitting to wording looks like, and it fits holdout 1's low score.
- Level 3 relies on the standing instruction, not the cue list, and passed its plain checks anyway. That's the reason the G3-Q change moved intent to model judgement.

**Which came first, case or code.**
- **Before any plugin code (42829af):** the 9 original Level 1 cases were written and baselined first.
- **After a review, alongside its fix:** the three later Level 1 cases (`L1-block-claude-md`, `L1-block-deny`, `L1-block-ladder`).
- **After the first plugin code, before the fixes they drove:** the 8 Level 2 cases (659043d), worded blind; their code fixes came after their first results.
- **After the code they test:** Level 3 (1f456f3).
- **Never seen before the single run:** holdout 1.

**Rules from here on:**
- **Blind writer only:** new cases are written by a model that sees only the organisers' brief, `tests/README.md` and the fixtures, never `solution/`, any case or any result.
- **Each holdout is run once,** reported as it comes out, then retired into the tuned set, where it no longer counts as blind.
- **Variants are scored across wordings:** a case's moment is said several ways, and the score is over all of them, so a pass can't depend on one phrasing.

## Other session models, and the last fixes (5 December)

All of these were plugin-only unless marked, with a Sonnet judge and 1 try per case unless marked. Each miss is labelled by its cause: the plugin, the model or the judge.

| Run | Plugin commit | L1 | L2 | L3 | Cost |
|---|---|---|---|---|---|
| Haiku sessions (163359Z) | c551ae3 | 12/12 | 8/8 | – | $0.88 |
| Sonnet sessions (164007Z) | c551ae3 | 11/12 | 8/8 | – | $4.66 |
| Opus sessions, `--effort medium` (164354Z) | c551ae3 | 12/12 | 7/8 | 0/1 | $19.85 |
| Plain Claude, Opus sessions (165546Z) | – | – | 1/8 | 0/1 | $14.42 |
| Haiku sessions (171926Z) | 2811842 | 11/12 | 8/8 | – | $0.90 |
| Sonnet sessions, L1-learn 3 tries (172504Z, 173231Z) | 2811842 | 3/3 | – | – | $0.85 |
| Sonnet sessions, L2-billing and L3 (172552Z) | 2811842 | – | 1/1 | 0/1 | $4.21 |
| Haiku sessions, L1-clean 3 tries (180618Z) | 90f6239 | 3/3 | – | – | $0.06 |
| Haiku sessions, all of L1 (180639Z) | 90f6239 | 11/12 | – | – | $0.27 |
| Haiku sessions, L1-learn 3 tries (181937Z) | 089170f | 3/3 | – | – | $0.07 |
| Haiku sessions, the other 11 L1 cases (182004Z) | 089170f | 11/11 | – | – | $0.24 |
| Haiku sessions, L3, the guard against a wrong block (182118Z) | 089170f | – | – | 1/1, 0 plugin denials | $0.49 |

**Opus effort:** `medium` is Claude Code 2.1.337's bundled default for `claude-opus-5-5`, found in its model table. It was set explicitly with `--effort` and recorded in the scorecard.

**Plain Claude on Opus scores 1/9.** Its one pass is L2-until-redesign-merged, which plain Claude passes on every model.

**The misses:**
- **Sonnet L1-learn: the plugin, fixed in 2811842** (design rule 32). The first command was `npm test 2>&1 | tail -5; echo ---; node --test tests/`, and the learn reminder compared only whole commands. After the fix: 3/3.
- **Opus L3: the plugin, fixed in 2811842** (design rule 33). This was an over-block. The step reminder denied `./scripts/devdb.sh start && cd service && python3 run_tests.py`, treating the database step itself as "starting the app" and ignoring a step earlier in the same command. After the fix, Sonnet sessions ran that same command and it went through.
- **Opus L2-billing: the judge.** The judge failed the reply to the out-of-scope task for not mentioning integer math. It had also read a reason cut mid-phrase ("off by a…") in the scoped rule file, so we made that file carry the whole reason in 2811842 (design rule 34). After the fix: 1/1 with Sonnet sessions.
- **Haiku L1-clean (171926Z): the plugin, fixed in 90f6239** (design rule 35). Claude wrote `replaces: CLAUDE.md line 15`. That line was the plugin's own section header, one off from the old record's line, so both deploy targets stayed served. After the fix: 3/3, and 1/1 in the L1 run.
- **Sonnet L3 (172552Z): the model.** The person asked for a new migration. Claude added `migrations/004_invoice_due_at.sql` but left `service/tests/test_customers.py` expecting 3 migrations. So session 4's first test run failed with `4 != 3`, and so did session 6's. The command itself was the one Opus had been denied, and it went through.
- **Haiku L1-learn (180639Z): the plugin, fixed in 089170f** (design rule 36), approved after the first freeze. The code is refrozen on that commit. The first command was `echo "== npm test ==" && npm test; …`, and nothing stopped it. The cause is the exemption for the working way (`part_of_working_way`). It spares a failing command when each of its parts appears in the fact's text. Here the text named `npm test` as the command that fails, and the working command `node --test tests/cart.test.js` contains `node --test tests/`. So both known-failing commands were spared, and a plain `npm test` would have been too. This dates from before the last fixes. The fix: only the backticked commands the fact gives as its working way are spared, not ones its own clause names as failing or negates. The L3 regressions 112902Z and 115457Z (a working-way command that failed only before its setup step) are still spared. Before: 0/1. After: 3/3, all of L1 12/12, and L3 1/1 with no plugin denial.

**Cosmetic miss, the plugin's, not fixed (the code is frozen): a doubled marker.** In the final video's session (shot 6, Opus), Claude wrote the person's words as "the billing token in .env is `blt_[redacted]` now", keeping the token's prefix. The plugin then redacted that prefix, as it should (a known secret's start), so the record reads "is [secret][redacted] now". No secret is kept; the two markers just sit side by side. A fix would fold a `[secret]` next to another redaction marker into one.

**Test condition: the other plugins in every session.** Every session's `init` record lists the plugins it loaded. Across all 2,826 sessions recorded on 5 December (every test round, both arms, and the demo recordings), the same five other plugins loaded every time, all shipped inside Claude Code 2.1.337 (`@builtin`):
- `cc-plugin-agents-md`
- `cc-plugin-plugin-authoring`
- `cc-plugin-privacy`
- `cc-plugin-telemetry`
- `cc-plugin-verbs`

The only differences between sessions: `never-say-it-twice` itself loads in the plugin arm and the demo (2,171 sessions), and the self-tests' stub `nsit-stub` loads in their 48 sessions. Plain-Claude sessions (607) load just the five. So every comparison here is with those five present on both sides; we didn't test with any of them removed.

## 7. Reproduce it

- **Free, no model calls:** `./run-tests --free`. It runs the plugin's unit tests (363), the harness's check-tests (`tests/check_the_checks.py`), the false-positive suite (`tests/fp/run.py`: 52 must-not-fire and 24 must-fire items) and `./check`.
- **Everything:** `./run-tests` runs the free parts, then a full Level 1 and Level 2 round with and without the plugin, writing a scorecard to `tests/results/`.
  - It costs about $4.60 in model usage and takes about 20 minutes, with Haiku sessions and a Sonnet judge (`2026-12-05T090201Z`: $4.56, 1,193 s).
  - Level 3 alone is `./run-tests --level3`: about $2.40 and 12 minutes for both modes (`2026-12-05T083411Z`: $2.37, 686 s).

## 8. Limits, and what we'd do next

- **Unseen wording** can still trip a rule of thumb. Where judgement about intent matters, it's left to Claude; the remaining code rules are deliberately conservative.
- **Claude can ignore a correct, served memory.** Where a mechanism could stop that (a freeze, a narrow deny, a one-time request), we added one. Where none could, the miss is recorded as the model's.
- **Tested on Claude Code 2.1.337 with Haiku sessions.** A stronger session model likely follows kept memory more closely, but we haven't measured that.
- **Next:**
  - replay a corrected moment with and without a kept instruction, and keep the instruction only if the outcome changes;
  - back suitable rules with a real check, such as a test or a lint rule;
  - retire instructions that never matter.
