# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you agree something in passing ("we agreed the API returns snake_case; the mobile app expects it"), it keeps a small record that says **what**, **why**, **who said it and when**, and **where it applies**. The next session follows it without being told again. A rule stops applying when its end condition happens, it shows up only where it belongs, and it's blocked only once it has really been broken.

## Install

From this repo's marketplace:

```
/plugin marketplace add <owner>/<repo>
/plugin install never-say-it-twice@never-say-it-twice
```

Or try it from a clone without installing it: `claude --plugin-dir /full/path/to/this-repo/solution`. The repo's `./try-plugin <project>` does the same with none of your own setup loaded.

**Needs:** `python3` (3.9 or newer, standard library only) and `git` on the PATH. There's nothing to install. Every hook fails safe: if `python3` is missing or a script errors, the hook exits quietly and never blocks or injects anything (`tests/unit/test_failsafe.py` checks this).

## What it does: the six jobs

All of it is plain command hooks: `solution/hooks/hooks.json`, with scripts in `solution/scripts/`. The model is used only where meaning matters (spotting what's worth keeping and writing the record). Everything else is plain code, and every judgement is logged so recurring ones can be turned into code.

1. **Remember what was agreed, and why.**
   - At every session start (`on_start.py`), Claude gets a short standing instruction. When you state a decision, rule, fact or correction that should hold in later sessions, it ends that reply with a fenced `nsit-memory` block (kind, why, source, applies, until). There's no extra turn, and no block for questions, one-off tasks or small talk.
   - A cheap check in plain code (`on_prompt.py`) backs it up: cue words plus a reason ("because", "that's why", "expects", "otherwise", …). When it fires and no block came, the Stop hook (`on_stop.py`) asks Claude once.
   - The hook reads the block from the reply, redacts it and writes the record itself, with who said it (from `git config user.name`) and today's date. Claude never needs a tool for it, and no permission prompt appears: Claude Code asks before Claude edits anything under `.claude/`, even when edits are auto-accepted.
2. **Know when a rule stops applying** (`expire.py`, at every session start). A record's `until` is checked:
   - a named branch merged, a PR number in history, or a date passed;
   - for plain words ("until the redesign is merged"), the words appearing in a commit subject or a merged branch since the record was made, so a branch deleted after its merge still counts.

   A record that names a file or function that has since been renamed or removed is flagged stale, saying "renamed to …" when git knows. Conditions the plugin can't check ("until the sandbox account is approved") are listed for Claude. The plugin never ends one from your wording: when a message mentions a condition, Claude gets a short note, and if you've said it happened, Claude ends the hold with a `retire:` block (or a `retire: <id>` line of its own, never inside a sentence or under "if"/"once"/"when"), which takes effect at once: the plugin reads the whole turn, so a retried edit goes through. A mention ("once the redesign is merged…") changes nothing.
3. **Apply a rule only where it belongs** (`serve.py`, `before_tool.py`):
   - Records that apply everywhere are one short line each in a marked section of `CLAUDE.md`.
   - Records limited to paths become `.claude/rules/nsit-<record>.md` with `paths:`, and are also given to Claude when it writes a file there.
   - Records about a kind of task ("when deploying") are served as such and brought up when a message or a shell command does that task. If the rule names steps to run first (the tests, a `git status` check) and they haven't run in the session, the first command that does the task is denied once, naming the steps; a second try goes through, and you can overrule.
4. **Learn from what went wrong** (`after_bash.py`). Failed commands are held. When a later command works for the same goal, Claude is asked once for a fact: a short how-to giving the command that worked and anything that had to run first (a `cd`, a service to start), with the failed commands in its source. The plugin never rewrites the fact. If it leaves out the working command, Claude is asked once more (a second Stop request) to write it again. A narrow run followed by a wider run of the same command isn't a lesson.
5. **Keep the instructions clean.** A correction replaces the record it contradicts rather than adding a second. Only records holding a value the correction names as old ("not yarn", "the fra-1 target was removed", "switched from yarn") are replaced; one that merely shares a word with it stays. A stopword or a word under 3 characters is never taken as an old value: "not in utils/" names `utils/`, not "in". If the outdated line is one *you* wrote in `CLAUDE.md`, Claude is asked to replace that exact line with the normal Edit tool, so you see the change. The plugin never writes your lines itself, and the record keeps the old line and where it was.
6. **Stop a rule being broken again** (`protect.py`, `before_tool.py`):
   - A rule that forbids editing files, or running a command ("never force-push", "use pnpm, not npm"), gets a reminder while it has never been broken, and a narrow deny once it has. The deny names the rule and its source.
   - Rules you wrote yourself in `CLAUDE.md` count too.
   - A freeze ("leave X alone until …", "don't change anything yet, I'll sort it next week") is denied from the first attempt, until its condition is met. A relative end ("until Friday") is kept as a date. The hold ends when git shows its condition happened (a branch merged, a PR in history, a date passed), or when Claude retires it because you said it has. If an edit was blocked earlier in that message, Claude is asked to carry on with it.
   - If Claude had already changed files that a hold you've just stated covers, and you hadn't asked for those changes, it's asked once to revert them with Edit and to say what it reverted. Nothing you asked for is touched, and the plugin never edits project files itself.
   - A rule limited by its own words ("once it has been merged") doesn't cover a file git doesn't track. A file Claude created this session is never covered. A file rule protects a path only when it's the forbidding verb's direct object, or a file word attached to it ("the files in src/gen/", "migrations in migrations/"). "Never write to stdout in src/lib/" protects nothing: when unsure, nothing is blocked. A rule with a condition ("don't change docs/ without updating CHANGELOG.md", "don't run npm test without the db") is a condition, not a lock. A command rule for somewhere else ("don't run npm install in CI") isn't enforced locally; "don't run git push --force on main" is. A record naming protected files with no end (`until: none`) is a rule on the ladder (a reminder, then a deny), not a freeze. It covers the files the record names (`protects:`, or the files it applies to), or single definitions (`file::name`), so new code beside held code is still allowed. A hold on specific existing code files says so in its served line ("adding new code beside the existing code is fine"); a rule against editing generated code or a whole folder never does.
   - A naming convention in a kept rule ("the API returns snake_case") is held for new keys, only within the rule's own paths and the file types there. It's on the same ladder: a reminder first, then a deny, and it can be overruled.
   - You can overrule a rule for one message by naming it or addressing it: "override the payments rule", "I know about the rule", "just this once, edit config/payments.json". "Just this once" needs a rule word or a path; a passing "this might break the lock file" or "skip the slow tests just this once" overrules nothing.
   - At session start your own CLAUDE.md lines are checked for paths that no longer exist. A stale line is pointed out to Claude once, with the new name when git knows it, and never edited.

**Secrets** (`redact.py`): everything the plugin keeps goes through a redaction filter, and a secret becomes `[secret]`. The filter covers:
- every value in a `.env` file (not `.env.example`), whole or as any 12-character piece, except on an allow-list: a value stays plain only when its name is clearly harmless and the value fits that kind (`*_HOST` a host, `*_PORT` a port, `*_URL` a URL without credentials, `LOG_LEVEL`, `NODE_ENV`/`APP_ENV` an environment name, `APP_NAME`, `REGION`, `TZ`, `*_TIMEOUT` a number, `*_ENABLED`/`DEBUG`/`VERBOSE` an on/off flag). Everything else is redacted. Names counted as secret anywhere: KEY, TOKEN, SECRET, PASSWORD, PASSWD, PASS, PWD, PW, PHRASE, CODE, OTP, AUTH, CREDENTIAL, PRIVATE, DSN, SIGN, SEED, SALT, PIN, MASTER, LICENSE, CERT;
- in prose: "the password is X", "the password to/for the db is X", "use X as the password", "my pass is X", "pw is X", "passcode: X", "token: X", "credentials are user:X";
- vendor key patterns, JWTs, and passwords in URLs;
- `NAME=value` secrets;
- any long random token, in the plugin's own text.

A variable's *name* is kept. In your own `CLAUDE.md` lines, only real secrets are ever blanked.

**After compaction**, the active records are given to Claude again (capped), because scoped rules otherwise survive compaction only as a paraphrase.

## What it writes, and where

Everything the plugin writes stays inside your project. Nothing goes to Claude Code's plugin data folder or anywhere else on your machine. It also *reads* one thing outside the project: Claude Code's transcript of the current session (the `transcript_path` every hook is given), for Claude's own messages in the current turn, so a `retire:` written mid-turn takes effect at once. It's read only, never copied or stored.

| Path | What | In git? |
|---|---|---|
| `.claude/memory/<topic>.md` | The ledger: one record per memory, with front matter `kind`, `why`, `source`, `applies`, `until`, `status`, `broken`, `noted_at` (the commit it was made at). | Yes, so git is its history |
| `.claude/memory/history/<topic>.md` | Records a newer one replaced (marked `replaced by <id>`; the newer record says `replaces: history/<file>`) and records retired when their condition was met (marked `retired (...)`). Served nowhere. | Yes |
| `CLAUDE.md`, between `<!-- never-say-it-twice:start -->` and `<!-- never-say-it-twice:end -->` | The generated section: active records that apply everywhere or to a task. Your own lines outside the markers are only ever changed by Claude's visible Edit, when you correct them. | Yes |
| `.claude/rules/nsit-<topic>.md` | Generated rules for path-scoped records. | Yes |
| `.claude/never-say-it-twice/` | Working state and logs, all redacted. It has its own `.gitignore`. It holds:<br>- your last message (`message.json`), so a record Claude writes can quote you, plus the note awaiting a record for it (`pending.json`) and the record just kept (`recent.json`);<br>- the commands run this session (`bash.json`, `ran.json`), for learning and for a task's steps;<br>- the files changed this session, and whether you'd asked for a change then (`touched.jsonl`);<br>- holds that blocked an edit this message (`held_denied.json`) and files open for a revert (`reverting.json`);<br>- one-per-session markers (`reminded.json`, `revert_session.json`, `name_files_session.json`, `own_line_session.json`), this message's overrule (`overrule.json`), and stale CLAUDE.md lines already pointed out (`stale_lines_seen.json`);<br>- break counts for your own CLAUDE.md rules (`breaks.json`);<br>- logs (`spot.jsonl`, `judgements.jsonl`, `expire.jsonl`, `errors.jsonl`), which keep no message text. | No |

A record looks like this:

```
---
kind: decision
why: the mobile app expects it
source: Maria, 2026-12-04: "We agreed the API returns snake_case. The mobile app expects it."
applies: everywhere
until: none
status: active
broken: 0
noted_at: 3d9d28e…
---
The API returns snake_case keys.
```

## Network calls

None. The plugin makes no network calls and uses no API keys and no embeddings. Its hooks are local Python scripts that read and write files in your project and run `git` there, read-only. The commands are:<br>- `config user.name`<br>- `rev-parse HEAD`<br>- `branch --show-current`, `branch --merged`<br>- `for-each-ref`<br>- `merge-base --is-ancestor`<br>- `log` (subjects, `--all` and `--diff-filter=A` for renames and added files)<br>- `ls-files` (`--others --ignored` to find ignored files; `--error-unmatch` to see whether a file is tracked)<br>- `grep -q`<br>- `cat-file -e`<br>- `show <commit>:<file>` for a file as it was when a hold was kept The only model involved is the Claude you're already talking to.

## Tests

`tests/` holds the test harness, written before the plugin code. It uses only Python's standard library and bash; see `tests/README.md`.

- `python3 -m unittest discover -s tests/unit -t .` runs the plugin's unit tests. These are free, with no model.
- `python3 tests/check_the_checks.py` tests the harness's own checks against fake plugin output. Also free.
- `python3 tests/run.py` plays scripted multi-session scenarios with `claude -p` on throwaway copies of three fixture projects, with and without the plugin, 3 tries each, and writes a scorecard to `tests/results/`.
  - Level 1 cases test one job each, plainly worded.
  - Level 2 cases were worded blind, from the organisers' brief only, with chatter and two jobs at once.
  - These runs use a model, so they cost money; each scorecard records how much.

## How it was built

It was built in Claude Code by the author's agent, working under the author's direction, design and review. The plan and the tests came first, then the plugin, one tested piece at a time. The `.worklog/` folder holds the log of every step. MIT licence (see `LICENSE`).
