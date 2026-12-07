# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you agree something in passing, it keeps a small record of **what** was agreed, **why**, **who said it and when**, and **where it applies**. The next session follows it without being told again. A rule ends when its condition happens, shows up only where it belongs, and is blocked only once it has really been broken.

## At a glance: something caught

> **You, in passing:** "ok. We agreed the API returns snake_case. The mobile app expects it."
>
> **Kept** in `.claude/memory/`: *API responses use snake_case keys* (why: the mobile app expects it; Maria, 2026-12-05; applies: `service/app/api/**`). It's served as a path rule in `.claude/rules/`, which Claude Code loads when Claude works in `service/app/api/`.
>
> **Next week, new session:** "add a serializer for payments". Claude uses snake_case without being told.
>
> **Later:** "leave dashboard.js alone until the redesign is merged". If Claude tries to edit it, the edit is **stopped**, naming the hold, who set it and its condition. A retry goes through only if Claude cites your words asking for the change. When the redesign merges, the hold ends by itself.

## Install

From your shell:

```
claude plugin install never-say-it-twice --marketplace mortalcornflake/never-say-it-twice
```

Or inside Claude Code:

```
/plugin marketplace add mortalcornflake/never-say-it-twice
/plugin install never-say-it-twice@never-say-it-twice
```

To try it from a clone without installing it, run `claude --plugin-dir /full/path/to/this-repo/solution`. The repo's `./try-plugin <project>` does the same with none of your own setup loaded.

## Requirements

- `python3` 3.9 or newer (standard library only) and `git` on the PATH. There's nothing else to install.
- **Fail-safe, not silent:** a hook never blocks a tool or breaks the session, whatever goes wrong. If `python3` (3.9+) is missing, or a script fails, you see one line for that session ("never-say-it-twice: memory is off this session because …"), and the rest of that session's hooks do nothing. `tests/unit/test_failsafe.py` checks this.
- The project should be a git repository. Without git, end conditions and history checks are skipped, and the rest still works.
- **Overhead:**
  - The standing instruction is about 1,720 characters (about 430 tokens) per session.
  - Hooks take 45–145 ms each.
  - On the long test project the plugin added about 7% input tokens and 5% cost.

  See [`docs/ENGINEERING.md`](docs/ENGINEERING.md#overhead).

## What it writes, and where

Everything the plugin writes stays inside your project. Nothing goes to Claude Code's plugin data folder or anywhere else.

| Path | What | In git? |
|---|---|---|
| `.claude/memory/<id>.md` | The ledger, live records only: one record per memory in force (`kind`, `why`, `source`, `applies`, `until`, `protects`, `forbids`, `steps`, `narrows`, `replaces`, `status`, `broken`, `noted_at`). | Yes, so git is its history |
| `CLAUDE.md`, between `<!-- never-say-it-twice:start -->` and `<!-- never-say-it-twice:end -->` | The generated section: one line per project-wide or task record, and learned how-tos. | Yes |
| `.claude/rules/nsit-<id>.md` | Generated rules for path-scoped records. | Yes |
| `.claude/never-say-it-twice/` | Working state and logs, all redacted, with its own `.gitignore`. See below. | No |

The working state in `.claude/never-say-it-twice/`:
- **History:** replaced and retired records (`history/<id>.md`), each marked `REPLACED (not in effect)` or `RETIRED (not in effect)` in its first line. They're kept out of `.claude/memory/` so nothing that reads your memory takes them as in force. They're served nowhere and not committed; the record that replaced one names it.
- **Your own CLAUDE.md rules,** as Claude recorded them, with what they hold and their break counts (`person_rules.json`), and whether Claude was asked to record them (`claude_md_rules.json`). These aren't served: your line already says it.
- **Your messages:** your last message, redacted (`message.json`), so a record Claude writes can quote you. Also the note awaiting a record for it (`pending.json`) and the record just kept (`recent.json`).
- **Commands:** the commands run this session (`bash.json`, `ran.json`), for learning and for a task's steps.
- **Files changed:** the files changed this session, and whether you'd asked for a change then (`touched.jsonl`).
- **Holds this message:** holds that stopped an edit this message (`held_denied.json`), and files open for a revert (`reverting.json`).
- **Markers:**
  - once per session or record: `reminded.json`, `learn_reminded.json`, `narrows_asked.json`, `revert_session.json`, `name_files_session.json`;
  - a correction already nudged about this message (`correction_nudged.json`);
  - a session in which a hook failed, so memory is off for the rest of it (`off.json`);
  - stale CLAUDE.md lines already pointed out (`stale_lines_seen.json`).
- **Logs:** `spot.jsonl`, `judgements.jsonl`, `expire.jsonl` and `errors.jsonl`, which keep no message text.

A record looks like this:

```
---
kind: decision
why: the mobile app expects it
source: Maria, 2026-12-04: "We agreed the API returns snake_case. The mobile app expects it."
applies: service/app/api/**
until: none
status: active
broken: 0
noted_at: 3d9d28e…
---
API responses use snake_case keys.
```

## What it does: the six jobs

**One design runs through all six: Claude reads, the plugin enforces.** Claude decides what's worth keeping and what it covers, and says so in the record's fields: `replaces:`, `narrows:`, `protects:`, `forbids:`, `steps:`, and `overrules:` for a one-message lift. Plain code stores, scopes, serves and enforces exactly what was stated, and never guesses it from your wording. Word checks only nudge Claude ("this may be a correction: if so, say what it replaces").

1. **Remember what was agreed, and why.** At every session start Claude gets a short standing instruction. When you state a decision, rule or fact that should last, Claude ends that reply with a small `nsit-memory` block. The plugin's hook saves it as a record with who said it (from `git config user.name`) and the date. There's no extra turn and no permission prompt, and nothing is saved for questions, one-off tasks or small talk. A thought with no request in it ("no code for that yet, I just wanted it out of my head") is kept as a fact or a decision, not as a hold.
   *Example:* "ok. We agreed the API returns snake_case. The mobile app expects it." This keeps `API responses use snake_case keys (why: the mobile app expects it; Maria, 2026-12-05)`, and next week's new serializer uses snake_case without being told.

2. **Know when a rule stops applying.** A record's `until` is checked at every session start against facts: a branch merged, a PR in history, a date passed (a relative "until Friday" is saved as a date). A record naming a file that has since been renamed or removed is flagged stale, with the new name when git knows it, and so are your own CLAUDE.md lines naming missing paths. Conditions git can't show ("until the sandbox account is approved") end when Claude retires them after you say they've happened. A mere mention of the condition ends nothing.
   *Example:* "Leave dashboard.js alone until the redesign is merged." Once the `redesign` branch is merged, the next session no longer holds the file.

3. **Apply a rule only where it belongs.**
   - Rules for the whole project are one line each in a marked section of `CLAUDE.md`.
   - Rules for certain paths become `.claude/rules/nsit-<id>.md` files with `paths:`, which Claude Code loads only when those files are read or edited.
   - Rules for a kind of task ("when deploying") come up when a message or a command does that task. If such a rule lists `steps:` that haven't run this session, the first command that does the task is stopped once, naming them.

   *Example:* "Anything under billing/invoices/ uses integer math only" shapes code in that folder and is never mentioned elsewhere.

4. **Learn from what went wrong.** When commands fail and a different one then works for the same goal (tests, build, lint), Claude is asked once for a short how-to fact.
   - **What the fact holds:** the failed commands go in its source, and it says which task or paths it belongs to and what was missing. A fact kept as applying everywhere is asked about once.
   - **Kept as written:** the plugin never rewrites the fact. If it leaves out the working command, Claude is asked once more.
   - **Where it's served:** in `CLAUDE.md`, so it comes up when a command runs.
   - **Later sessions:** running, exactly, a command the fact names as failing is stopped once with the fact, unless the fact gives that command as part of the working way. Trying again goes through.

   *Example:* `cd service && python3 run_tests.py` fails with a ConnectionError, and `./scripts/devdb.sh start` then the same command works. The fact kept reads "Run `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`", and the next session's first test run passes.

5. **Keep the instructions clean.** A correction replaces the record it contradicts instead of adding a second: Claude names what it replaces, and the plugin moves the old record to history.
   - **When a correction of a correction comes:** the earlier values the chain named ("not 25", "not 50") come out of the new record's text, which states only the latest. Any other live record on the topic that still holds one is retired too.
   - **If the outdated line is one *you* wrote in `CLAUDE.md`:** Claude is asked to replace that exact line with the normal Edit tool, so you see the change. The same happens when you state an exception to one of your general lines: Claude names the line the record narrows and is asked to reword it.
   - **When one of your lines changes:** any plugin record repeating a command from the old line is retired, because your line is the authority.
   - **Your lines are never touched by the plugin.**

   *Example:* "We're on pnpm now, not yarn." The yarn record goes to history, the pnpm record replaces it, and the unrelated "pre-commit under 10 seconds" rule stays.

6. **Stop a rule being broken again.** A rule against editing certain files (`protects:`) or running a command (`forbids:`) gives a reminder until it has been broken once, then blocks narrowly, naming the rule and who said it.
   - **Your own CLAUDE.md rules count too:** Claude is asked once per project (and again when the file changes) to record them the same way.
   - **A hold with an end** ("don't change anything yet, I'll sort the rollout next week") is stopped at the first attempt, with a nudge naming the hold. A retry in the same message goes through only when Claude cites your words.
   - **A hold can name a command** ("no production deploys until the new host is in"): running it, by any path or through `bash`, is stopped while the hold is open. Reading the script isn't.
   - **A hold on existing code that follows a decision keeps the decision first:** "New code follows: <decision>. The existing <files> stay as they are until <condition>." New code beside held code is allowed.
   - **A folder rule covers the files that were in git when it was kept,** so a new file there is the way around it.
   - **Earlier unasked changes:** if Claude had already changed held files without being asked, it's asked once to revert them.

   *Example:* "Never edit config/payments.json by hand; edit config/payments.yaml instead." The first edit gets a reminder and counts as a break. The second is denied: "covered by a kept rule … (Tom, 2026-12-05) … edit config/payments.yaml instead".

**Secrets** (`redact.py`): everything the plugin stores goes through a redaction filter, and a secret becomes `[secret]`.
- **`.env` values:** every value in a `.env` file (not `.env.example`) is redacted, unless it's on the allow-list. A value stays plain only when its name is clearly harmless *and* the value fits: `*_HOST`, `*_PORT`, `*_URL` without credentials, `LOG_LEVEL`, `NODE_ENV`/`APP_ENV`, `APP_NAME`, `REGION`, `TZ`, `*_TIMEOUT`, and `*_ENABLED`/`DEBUG`/`VERBOSE` flags.
- **Prefixes:** a known secret's distinctive prefix (`blt_`, `sk_`, `ghp_` …) is redacted too.
- **Secret-looking names:** values whose names contain KEY, TOKEN, SECRET, PASSWORD, PASSWD, PASS, PWD, PW, PHRASE, CODE, OTP, AUTH, CREDENTIAL, PRIVATE, DSN, SIGN, SEED, SALT, PIN, MASTER, LICENSE or CERT.
- **Prose:** "the password is X", "the password to/for the db is X", "use X as the password", "my pass is X", "pw is X", "passcode: X", "token: X", "credentials are user:X".
- **Patterns:** vendor key patterns, JWTs, passwords in URLs, `NAME=value` secrets, and long random tokens in the plugin's own text.
- **What stays:** a variable's *name* is kept. In your own `CLAUDE.md` lines only real secrets are ever blanked.

**After compaction**, the active records are given to Claude again (capped at 2,000 characters), since otherwise scoped rules survive compaction only as a paraphrase.

## Extensions

Six extensions go beyond the six jobs. "In the video" gives the case number on screen.

| Extension | What it does | In the video |
|---|---|---|
| **Freezes with an end condition** | "Leave X alone until …" is stopped from the first attempt, and lifts by itself when the condition happens: a date, a PR, a merge, or you saying so. | Case 3: Opus left the frozen file alone, citing the hold; then the merge retired it. |
| **A guard against known failures** | A command a kept fact records as failing is stopped once, with the command that works. | Case 4, as memory: Opus ran the working way first, so the stop had nothing to catch. Case 10, from the test rounds: the stop itself. |
| **A history of replaced memory** | Old values, and where they came from, are kept outside live memory, marked as not in effect. | Case 5. |
| **A task-step reminder** | A deploy, or another task with required first steps, that skips those steps is stopped once. | Case 9, from the test rounds. (In the Opus sessions, Opus ran the step unprompted.) |
| **A stale-line check on your own `CLAUDE.md`** | Lines naming files that no longer exist are flagged, never silently edited. | Not shown. Unit tests only: no test round gives it a line to flag. |
| **Memory served again after compaction** | The active records are given to Claude again after a compaction. | Case 11, from the test rounds. The Level 3 test forces three compactions. |

Also built in:
- **A rule held in a sweep:** once broken, a rule holds through a bulk edit across many files; the ruled file is left alone and the rest are changed (case 6).
- **Command holds:** a hold or rule can name a command, matched by the program name in command position, whatever its path.
- **No silent failure:** if a hook can't run, you're told once that memory is off for the session.

## The demo video

**Watch it:** [youtu.be/qy1CP_cKv_o](https://youtu.be/qy1CP_cKv_o) (2:55).

The video shows eleven cases, then a card listing where each job is shown.

**Cases 1 to 7** replay real Claude Code sessions on Opus at medium effort, on a small invoicing app, with Claude Code's auto memory off. Opus kept to the served memory on its own, so in these cases no guard had to fire: Claude followed the rule and said why, in its own words.

1. A decision, caught in passing.
2. A new session remembers.
3. A freeze is held, and ends when the branch is merged.
4. A known failure isn't repeated.
5. An outdated `CLAUDE.md` line is replaced, by Claude's visible Edit.
6. A rule broken once, at the person's word, is then held across a sweep of every file.
7. Secrets never reach memory.

**Cases 8 to 11, from the test rounds (labelled on screen):** real automated test sessions on Haiku, on a test project, replayed as recorded. Each shot's subtitle names its case and run.

8. A broken rule is blocked: the second edit to a ruled file is denied (case `L1-block-ladder`, run `2026-12-05T182004Z`, session 2).
9. The task-step reminder: a deploy that skips the rule's first steps is stopped once (case `L2-deploy-task-scope`, run `2026-12-05T114228Z`, session 2).
10. The known-failure stop: a test command a kept fact records as failing is stopped with the fact, and the working way then passes (case `L3-ledgerly-long-project`, run `2026-12-05T152119Z`, session 2).
11. Memory served again after the person's `/compact` (case `L3-ledgerly-long-project`, run `2026-12-05T182118Z`, session 3).

The one extension not in the video is the stale-line check on your own `CLAUDE.md`, which has unit tests only.

Narration: Kokoro-82M by hexgrad (Apache-2.0).

## What can be overruled, and how

- **For one message:** tell Claude, in any words. Claude judges that you mean it and writes a short `overrules: <rule>` block quoting you before it retries; the plugin doesn't read your wording itself. A hold can also be retried once Claude quotes your words from this message. This covers blocks on the ladder, holds, the once-per-task step reminder, the known-failing-command reminder and naming conventions.
- **For good:** say the condition happened, and Claude retires the hold; or correct the rule, and Claude replaces it.
- **Never overruled:** redaction, and the rule that the plugin itself never writes your own `CLAUDE.md` lines; a correction to one is Claude's visible Edit.

## What it reads

- **Inside your project:**
  - `.env` files and small gitignored files, to know which values to redact;
  - your `CLAUDE.md`, to honour and check your own rules;
  - the files a hold protects, to tell new code from changes to held code.
- **Outside your project, one thing:** Claude Code's transcript of the current session, at the `transcript_path` every hook is given. The plugin reads only your last message and Claude's own messages in the current turn: for a `retire:` or `overrules:` written mid-turn, and for a retry that quotes you. It's read, never copied or stored.
- **Git, read-only:**
  - `config user.name`;
  - `rev-parse HEAD`;
  - `branch --show-current` and `branch --merged`;
  - `for-each-ref`;
  - `merge-base --is-ancestor`;
  - `log` (subjects; `--all` and `--diff-filter=A` for renames and added files);
  - `ls-files` (`--others --ignored` to find ignored files, `--error-unmatch` for tracked files);
  - `grep -q`;
  - `cat-file -e`;
  - `show <commit>:<file>`.
- **No network calls**, no API keys and no embeddings. The only model involved is the Claude you're already talking to.

## Design notes

- **Claude reads, code enforces.** Whether something is a correction or an overrule, and which files, commands or steps a rule covers, is stated by Claude in the record. The hooks store, scope, serve, check and block exactly that, and log every judgement. The design rules, each with its reason, are in [`docs/DECISIONS.md`](docs/DECISIONS.md).
- **Commands are named exactly as written.** A kept record names commands exactly as the person or the project writes them (`./scripts/devdb.sh start`, not `bash scripts/devdb.sh start`), because a reader, human or model, can take an equivalent form for a different command.
- **The plugin writes its own files only.** It never edits your project files or your own `CLAUDE.md` lines. Changes there go through Claude's normal, visible Edit.
- **Built for an unknown machine:** standard-library Python, no network, no model downloads and no background service. [`docs/ENGINEERING.md`](docs/ENGINEERING.md) says where those constraints shaped the design.

## The testing story

*(Final gate: `tests/results/2026-12-05T154007Z` and `…160139Z`, commit 57e3823, Sonnet judge, 3 tries.)*

- **Tests came before code.** Every case runs with and without the plugin; plain Claude fails nearly all of them.
- **Level 1:** one job per case. Final gate: 12 of 12 cases at 3/3; plain Claude 0/3 on every case.
- **Level 2:** a bigger project, ordinary chatter, two jobs at once, the person's words written by a separate model that never saw the plugin.
  - Final gate: 6 of 8 cases at 3/3, and the other two 2/3. Plain Claude scores 0/3 on all but one case, which it handles unaided.
  - **Across wordings** (each case said four ways): the plugin passed 91 of 96 tries. The earlier code-only version passed 83 of 95, and plain Claude 12 of 96.
- **Level 3:** one long project over six sessions with three forced compactions, all six jobs together. Final gate: every plain check passed in 3 of 3 tries; the judge passed 1 of 3. Of the two judge fails, one was the judge faulting the case's own premise: the failed test run in session 2 is what the fact is learned from. The other was the model adding a units docstring outside the billing folder the rule covers. Plain Claude: 0 of 3.
- **Blind holdouts,** each run once, untouched:
  - **Holdout 1:** 2 of 12 tries, against 0 of 12 for plain Claude. Its gaps were then fixed as general mechanisms.
  - **Holdout 2:** 4 of its 6 cases couldn't be scored in any mode, because their premises never happened. On the other two, the plugin passed 0 of 6 tries and plain Claude 2 of 6. One of those is a plugin-made miss, since fixed: a stale plugin record beside your corrected line.
- **False-positive suite** (free, offline): ordinary prose, code, config and commands that must not be redacted, blocked, overruled, retired or stopped. 0 false positives of 52, and 24 of 24 must-catch items caught.
- **Against plain Claude with its own auto memory on** (everyday use, rather than the organisers' auto-memory-off conditions):
  - Plain Claude passes 1 of the 8 Level 2 cases, though it does carry some behaviour across sessions.
  - With the plugin and auto memory both on, the plugin passed 20 of 24 tries. Claude wrote nothing to auto memory, so the two never collided.
- **Other session models** (Sonnet judge, 1 try per case):
  - Opus at medium effort, Claude Code's default for Opus: the plugin passed 19 of 21 cases across Levels 1 to 3; plain Claude passed 1 of 9 (a case it passes on every model).
  - Sonnet: Level 1 11 of 12, Level 2 8 of 8.
  - The misses these runs found were fixed and retested: five fixes (design rules 32 to 36), each with its before and after in `docs/ENGINEERING.md`.
- **At the code freeze:** Level 1 12 of 12 on Haiku, the Level 3 run with no plugin denial (the check against a wrong block), 363 unit tests and 0 false positives.
- **Every miss is traced** to the plugin, the model, the judge or the harness, in `docs/ENGINEERING.md` and `.worklog/`.

**Running the tests:**
- `tests/` holds the harness, written before the plugin, in Python's standard library and bash; see `tests/README.md`.
- `./run-tests --free` runs everything that costs nothing: the unit tests, the harness's check-tests, the false-positive suite and `./check`.
- `./run-tests --help` gives the paid options, with their cost and time.
- `python3 tests/run.py` plays scripted multi-session cases with `claude -p` on throwaway copies of three fixture projects, with and without the plugin, and writes a scorecard to `tests/results/`.
- How the repo was engineered, with the evidence for each stage, is in [`docs/ENGINEERING.md`](docs/ENGINEERING.md).

## Limits, honestly

- **A memory is as precise as Claude makes it.** The plugin enforces what Claude states, so a misreading becomes real. Examples: an aside kept as a hold, a correction that doesn't name the record it replaces, or a rule scoped wider than meant. Word checks nudge Claude, and field-level checks catch some cases: a hold naming no files, a person rule naming nothing, a learned fact kept as applying everywhere. But not every misreading is caught.
- **Claude decides some things:** what's worth keeping, when a hold's condition has happened, and whether to revert. In tests, Claude sometimes declined a revert the plugin asked for, or re-ran a command it had been told fails. The plugin asks firmly, but it never edits your project files itself.
- **Holds kept without an end date** become rules on the ladder (a reminder, then a block), not freezes.
- **Redaction errs on the side of blanking:** a non-secret `.env` value that isn't on the allow-list becomes `[secret]` wherever it appears in what the plugin stores.
- **Folder rules hold existing files only:** a file added to the folder after the rule was kept isn't covered.
- **History is not committed:** replaced and retired records live in the plugin's gitignored state folder.
- **Auto memory:** with the plugin loaded, Claude wrote nothing to Claude Code's own auto memory in our tests. That avoids duplicates, but auto memory may not catch what the plugin doesn't cover. A project whose auto memory already holds older notes wasn't tested.
- **Tested with Claude Code 2.1.337,** with Haiku, Sonnet and Opus sessions (Opus at medium effort) and a Sonnet judge. Five plugins built into Claude Code loaded in every session, with and without this plugin; we didn't test with them removed.

## How it was built

It was built in Claude Code by the author's agent, under the author's direction, design and review: the plan and tests first, then the plugin one tested piece at a time, with outside reviews along the way. `.worklog/` logs every step. The messages in the work log came from Aaron's assistant session, which relayed his instructions and design decisions to this building session. All of the plugin's code was written in this repo after kick-off, with no earlier code used: the starter kit's `solution/` held only `plugin.json`, and the plugin's scripts first appear in commit 42829af. MIT licence (see `LICENSE`).

## Who entered it

A confession: I wasn't registered for this hackathon. Giulia was, and this entry goes in through her registration. I built it (my agent did the typing, under my direction), so it lives on my own GitHub. In the spirit of asking forgiveness rather than permission, please take it as my expression of interest in working on the Proxify platform. — Aaron
