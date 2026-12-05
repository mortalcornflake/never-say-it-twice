# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you agree something in passing, it keeps a small record of **what** was agreed, **why**, **who said it and when**, and **where it applies**. The next session follows it without being told again. A rule ends when its condition happens, shows up only where it belongs, and is blocked only once it has really been broken.

## Install

From a shell (Claude Code 2.1.337 documents this in `claude plugin install --help`):

```
claude plugin install never-say-it-twice --marketplace mortalcornflake/never-say-it-twice
```

Or inside Claude Code, in two steps:

```
/plugin marketplace add mortalcornflake/never-say-it-twice
/plugin install never-say-it-twice@never-say-it-twice
```

To try it from a clone without installing it, run `claude --plugin-dir /full/path/to/this-repo/solution`. The repo's `./try-plugin <project>` does the same with none of your own setup loaded.

## Requirements

- `python3` 3.9 or newer (standard library only) and `git` on the PATH. There's nothing else to install.
- **Fail-safe, not silent:** a hook never blocks a tool or breaks the session, whatever goes wrong. If `python3` (3.9+) is missing, or a script fails, you see one line for that session ("never-say-it-twice: memory is off this session because …"), and the rest of that session's hooks do nothing. `tests/unit/test_failsafe.py` checks this.
- The project should be a git repository. Without git, end conditions and history checks are skipped, and the rest still works.

## What it does: the six jobs

1. **Remember what was agreed, and why.** At every session start Claude gets a short standing instruction. When you state a decision, rule or fact that should last, Claude ends that reply with a small `nsit-memory` block. The plugin's hook saves it as a record with who said it (from `git config user.name`) and the date. There's at most one extra turn (when a cue fires and Claude didn't keep it unprompted) and no permission prompt, and nothing is saved for questions, one-off tasks or small talk.
   *Example:* "ok. We agreed the API returns snake_case. The mobile app expects it." This keeps `API responses use snake_case keys (why: the mobile app expects it; Maria, 2026-12-05)`, and next week's new serializer uses snake_case without being told.

2. **Know when a rule stops applying.** A record's `until` is checked at every session start against facts: a branch merged, a PR in history, a date passed (a relative "until Friday" is saved as a date). A record naming a file that has since been renamed or removed is flagged stale, with the new name when git knows it, and so are your own CLAUDE.md lines naming missing paths. Conditions git can't show ("until the sandbox account is approved") end when Claude retires them after you say they happened. The plugin only adds a note when your message mentions one, and a mere mention ends nothing.
   *Example:* "Leave dashboard.js alone until the redesign is merged." Once the `redesign` branch is merged, the next session no longer holds the file.

3. **Apply a rule only where it belongs.** Rules for the whole project are one line each in a marked section of `CLAUDE.md`. Rules for certain paths become `.claude/rules/nsit-<id>.md` files with `paths:`, which Claude Code loads only when those files are read or edited. Rules for a kind of task ("when deploying") come up when a message or a command does that task. If such a rule names steps to run first that haven't run this session, the first command that does the task is stopped once and the steps are named.
   *Example:* "Anything under billing/invoices/ uses integer math only" shapes code in that folder and is never mentioned elsewhere.

4. **Learn from what went wrong.** When commands fail and a different one then works for the same goal (tests, build, lint), Claude is asked once for a short how-to fact, with the failed commands in its source. The plugin never rewrites the fact. If the fact leaves out the working command, Claude is asked once more. A narrow run followed by a wider run of the same command isn't a lesson. The fact is asked to say which task or paths it belongs to ("when running the service tests") and what was missing; a fact kept as applying everywhere is asked about once. In a later session, running a command the fact names as failing, exactly, is stopped once with the fact; trying again goes through.
   *Example:* `cd service && python3 run_tests.py` fails with a ConnectionError, and `./scripts/devdb.sh start` then the same command works. The fact kept reads "Run `./scripts/devdb.sh start` first, then `cd service && python3 run_tests.py`", and the next session's first test run passes.

5. **Keep the instructions clean.** A correction replaces the record it contradicts instead of adding a second. Only records holding the value your correction names as old are replaced ("not yarn", "switched from yarn", "the fra-1 target was removed"). If the outdated line is one *you* wrote in `CLAUDE.md`, Claude is asked to replace that exact line with the normal Edit tool, so you see the change. The same happens when you state an exception to one of your general lines ("in workers/ we log with the logging module" against "every handler logs with print()"): Claude names the line the new record narrows, and is asked to reword it to carry the exception. The plugin never writes your lines itself. Replaced records move out of the ledger into the plugin's own `history/` folder, so the old value lives only there.
   *Example:* "We're on pnpm now, not yarn." The yarn record goes to history, the pnpm record replaces it, and the unrelated "pre-commit under 10 seconds" rule stays.

6. **Stop a rule being broken again.** A rule against editing certain files or running a command gives a reminder until it has been broken once, then blocks narrowly, naming the rule and who said it. Claude states what a rule covers (`protects:` files, `forbids:` a command); the plugin enforces exactly that and never guesses it from wording. Rules you wrote in `CLAUDE.md` count too: Claude is asked once per project (and again when the file changes) to record them the same way. A hold with an end ("don't change anything yet, I'll sort the rollout next week") is stopped at the first attempt, with a nudge naming the hold; a retry in the same message goes through only when Claude cites your words. A hold can name a command too ("no production deploys until the new host is in"): running it, by any path or through `bash`, is blocked from the first attempt while the hold is open; reading the script isn't. New code beside held code is still allowed, and the hold says so. If Claude had already changed held files without being asked, it's asked once to revert them.
   *Example:* "Never edit config/payments.json by hand; edit config/payments.yaml instead." The first edit gets a reminder and counts as a break. The second is denied: "covered by a kept rule … (Tom, 2026-12-05) … edit config/payments.yaml instead".

**Secrets** (`redact.py`): everything the plugin stores goes through a redaction filter, and a secret becomes `[secret]`.
- **`.env` values:** every value in a `.env` file (not `.env.example`) is redacted, unless it's on the allow-list. A value stays plain only when its name is clearly harmless *and* the value fits: `*_HOST`, `*_PORT`, `*_URL` without credentials, `LOG_LEVEL`, `NODE_ENV`/`APP_ENV`, `APP_NAME`, `REGION`, `TZ`, `*_TIMEOUT`, and `*_ENABLED`/`DEBUG`/`VERBOSE` flags.
- **Secret-looking names:** values whose names contain KEY, TOKEN, SECRET, PASSWORD, PASSWD, PASS, PWD, PW, PHRASE, CODE, OTP, AUTH, CREDENTIAL, PRIVATE, DSN, SIGN, SEED, SALT, PIN, MASTER, LICENSE or CERT.
- **Prose:** "the password is X", "the password to/for the db is X", "use X as the password", "my pass is X", "pw is X", "passcode: X", "token: X", "credentials are user:X".
- **Patterns:** vendor key patterns, JWTs, passwords in URLs, `NAME=value` secrets, and long random tokens in the plugin's own text.
- A variable's *name* is kept. In your own `CLAUDE.md` lines only real secrets are ever blanked.

**After compaction**, the active records are given to Claude again (capped at 2,000 characters), since otherwise scoped rules survive compaction only as a paraphrase.

**Against plain Claude:** under the organisers' conditions (auto memory off, as `./try-plugin` runs it), the final gate had the plugin at 6 of the 8 Level 2 cases at 3/3 (the other two 2/3), and plain Claude at 0/3 on all but one. That one is L2-until-redesign-merged, which plain Claude passes 3/3 and the plugin 2/3. With Claude Code's own auto memory on (everyday use), plain Claude still passes only that one case, though it does carry some behaviour across sessions (for example, deploy steps), and its notes live outside the project where these checks can't see them. With the plugin and auto memory both on, the plugin passed 20 of 24 tries on the 8 Level 2 cases; Claude kept everything through the plugin and wrote nothing to auto memory, so the two never collided. See [`docs/ENGINEERING.md`](docs/ENGINEERING.md#two-baselines-memoryless-claude-and-claude-with-auto-memory-on).

**Overhead:** about 370 tokens of standing instruction per session, and a median of about 430 tokens per message in all. Each hook takes 45–145 ms. On the long test project, the plugin added about 7% input tokens and 5% cost. See [`docs/ENGINEERING.md`](docs/ENGINEERING.md#overhead).

## What can be overruled, and how

- **For one message:** tell Claude, in any words. Claude judges that you mean it and writes a short `overrules: <rule>` block quoting you before it retries; the plugin doesn't read your wording itself. A hold can also be retried once Claude quotes your words from this message. This covers blocks on the ladder, holds, the once-per-task step reminder, the known-failing-command reminder and naming conventions.
- **For good:** say the condition happened, and Claude retires the hold; or correct the rule, and Claude replaces it.
- **Never overruled:** redaction, and the rule that the plugin never rewrites your own `CLAUDE.md` lines (it only blanks a real secret there).

## What it writes, and where

Everything the plugin writes stays inside your project. Nothing goes to Claude Code's plugin data folder or anywhere else.

| Path | What | In git? |
|---|---|---|
| `.claude/memory/<id>.md` | The ledger, live records only: one record per memory in force (`kind`, `why`, `source`, `applies`, `until`, `protects`, `status`, `broken`, `noted_at`). | Yes, so git is its history |
| `CLAUDE.md`, between `<!-- never-say-it-twice:start -->` and `<!-- never-say-it-twice:end -->` | The generated section: one line per project-wide or task record. | Yes |
| `.claude/rules/nsit-<id>.md` | Generated rules for path-scoped records. | Yes |
| `.claude/never-say-it-twice/` | Working state and logs, all redacted, with its own `.gitignore`. See below. | No |

The working state in `.claude/never-say-it-twice/`:
- **History:** replaced and retired records (`history/<id>.md`), each marked `REPLACED (not in effect)` or `RETIRED (not in effect)` in its first line. They're here, not in `.claude/memory/`, so nothing that reads your memory takes them as in force. Served nowhere, and not committed; the record that replaced one names it.
- **Your messages:** your last message, redacted (`message.json`), so a record Claude writes can quote you. Also the note awaiting a record for it (`pending.json`) and the record just kept (`recent.json`).
- **Commands:** the commands run this session (`bash.json`, `ran.json`), for learning and for a task's steps.
- **Files changed:** the files changed this session, and whether you'd asked for a change then (`touched.jsonl`).
- **Holds this message:** holds that blocked an edit this message (`held_denied.json`), and files open for a revert (`reverting.json`).
- **Markers:**
  - once per session or record: `reminded.json`, `learn_reminded.json`, `narrows_asked.json`, `revert_session.json`, `name_files_session.json`;
  - a correction already nudged about this message (`correction_nudged.json`);
  - your own CLAUDE.md rules as Claude recorded them, with what they hold and their break counts (`person_rules.json`), and whether Claude was asked to record them (`claude_md_rules.json`);
  - a session in which a hook failed, so memory is off for the rest of it (`off.json`);
  - stale CLAUDE.md lines already pointed out: `stale_lines_seen.json`.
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

## What it reads

- **Inside your project:**
  - `.env` files and small gitignored files, to know which values to redact;
  - your `CLAUDE.md`, to honour and check your own rules;
  - the files a hold protects, to tell new code from changes to held code.
- **Outside your project, one thing:** Claude Code's transcript of the current session, at the `transcript_path` every hook is given. The plugin reads only Claude's own messages in the current turn, so a `retire:` written mid-turn takes effect at once. It's read, never copied or stored.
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

- **Plain code where it can be, the model where meaning matters.** Hooks do the storing, serving, checking and blocking. Claude decides what's worth keeping and when a condition has happened. Every judgement is logged, so ones that recur can become code.
- **Commands are named exactly as written.** A kept record names commands exactly as the person or the project writes them (`./scripts/devdb.sh start`, not `bash scripts/devdb.sh start`), because a reader, human or model, can take an equivalent form for a different command.
- **What the plugin touches, exactly:** it writes its marked section of `CLAUDE.md`, `.claude/memory/`, its generated `.claude/rules/nsit-*` files and its state folder `.claude/never-say-it-twice/`. In your own `CLAUDE.md` lines it changes one thing only: a real secret (a known `.env` secret, a vendor key, a URL password) becomes `[secret]`. Everything else in your project, and every other change to your lines, goes through Claude's normal, visible Edit.

## The demo video

The video replays real Claude Code sessions on Opus at medium effort, on a small invoicing app. Opus mostly kept to the memory on its own, so most guards had nothing to catch there.

**Shown from the test rounds (shot 8, pink Haiku bar):** the block on a ruled file once the rule has been broken before. This is a real automated test session on a test project: case `L1-block-ladder`, run `2026-12-05T182004Z`, session 2, `claude-haiku-5-5`, replayed as recorded.

**Shown in neither the demo nor shot 8:**
- **the freeze block:** Opus left the frozen file alone in a sweep, citing the kept hold;
- **the known-failure guard (the learn reminder):** Opus, and a Haiku take of the same step, ran the working way first;
- **the task-step reminder:** Opus, and a Haiku take, ran the rule's step first.

The test rounds in `tests/results/` show each of them firing.

## Limits, honestly

- **Claude reads; the plugin enforces.** Whether something is a correction or an overrule, and which files, commands or steps a rule covers, is Claude's call, stated in the record. Word checks only nudge Claude ("this may be a correction"). So a memory is as precise as Claude makes it: a hold Claude keeps without naming files holds nothing, and Claude is asked once to name them.
- **Claude decides some things:** what's worth keeping, when a hold's condition has happened, and whether to revert. In tests, Claude sometimes declined a revert the plugin asked for, or re-ran a command it had been told fails. The plugin asks firmly, but it never edits your project files itself (only its own files, listed under what it writes).
- **Holds Claude kept loosely:** a hold kept without an end date becomes a rule on the ladder (a reminder, then a block), not a freeze.
- **Redaction errs on the side of blanking:** a non-secret `.env` value that isn't on the allow-list becomes `[secret]` wherever it appears in what the plugin stores.
- **Command and folder rules:** a command rule tied to a place ("in CI") isn't enforced locally, and one tied to a branch only applies on that branch. File rules protect only paths named directly as what's forbidden.
- **Tested with Claude Code 2.1.337,** with Haiku sessions and a Sonnet judge. In the final gate (57e3823), Level 1 was 12 of 12 cases at 3/3, Level 2 6 of 8 (the other two 2/3; on L2-until-redesign-merged plain Claude does better, 3/3 against 2/3), and Level 3 1 of 3 by the judge with every plain check passing. Each miss is traced in `docs/ENGINEERING.md`; none traced to the plugin.

## Tests

`tests/` holds the harness, written before the plugin, in Python's standard library and bash; see `tests/README.md`. How the repo was engineered, with the evidence for each stage, is in [`docs/ENGINEERING.md`](docs/ENGINEERING.md); the design rules are in [`docs/DECISIONS.md`](docs/DECISIONS.md). `./run-tests --free` runs everything that costs nothing; `./run-tests --help` gives the paid options with their cost and time.
- `python3 -m unittest discover -s tests/unit -t .` runs the plugin's unit tests (free, no model).
- `python3 tests/check_the_checks.py` tests the harness's own checks (free).
- `python3 tests/run.py` plays scripted multi-session cases with `claude -p` on throwaway copies of three fixture projects, with and without the plugin, and writes a scorecard to `tests/results/`. These runs cost money; each scorecard says how much.

## How it was built

It was built in Claude Code by the author's agent, under the author's direction, design and review: the plan and tests first, then the plugin one tested piece at a time, with outside reviews along the way. `.worklog/` logs every step. The messages in the work log came from Aaron's assistant session, which relayed his instructions and design decisions to this building session. All of the plugin's code was written in this repo after kick-off, with no earlier code used: the starter kit's `solution/` held only `plugin.json`, and the plugin's scripts first appear in commit 42829af. MIT licence (see `LICENSE`).
