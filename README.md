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

   A record that names a file or function that has since been renamed or removed is flagged stale, saying "renamed to …" when git knows. Conditions the plugin can't check ("until the sandbox account is approved") are listed for Claude, and end when you say they've happened.
3. **Apply a rule only where it belongs** (`serve.py`, `before_tool.py`):
   - Records that apply everywhere are one short line each in a marked section of `CLAUDE.md`.
   - Records limited to paths become `.claude/rules/nsit-<record>.md` with `paths:`, and are also given to Claude when it writes a file there.
   - Records about a kind of task ("when deploying") are served as such and brought up when a message or a shell command does that task. If the rule names steps to run first (the tests, a `git status` check) and they haven't run in the session, the first command that does the task is denied once, naming the steps; a second try goes through, and you can overrule.
4. **Learn from what went wrong** (`after_bash.py`). Failed commands are held. When a later command works for the same goal, Claude is asked once for a fact naming every failed command, the one that worked, and anything that had to run first (a `cd`, a service to start).
5. **Keep the instructions clean.** A correction replaces the record it contradicts rather than adding a second. Only records holding a value the correction names as old ("not yarn", "the fra-1 target was removed") are replaced; one that merely shares a word with it stays. If the outdated line is one *you* wrote in `CLAUDE.md`, Claude is asked to replace that exact line with the normal Edit tool, so you see the change. The plugin never writes your lines itself, and the record keeps the old line and where it was.
6. **Stop a rule being broken again** (`protect.py`, `before_tool.py`):
   - A rule that forbids editing files, or running a command ("never force-push", "use pnpm, not npm"), gets a reminder while it has never been broken, and a narrow deny once it has. The deny names the rule and its source.
   - Rules you wrote yourself in `CLAUDE.md` count too.
   - A freeze ("leave X alone until …", "don't change anything yet, I'll sort it next week") is denied from the first attempt, until its condition is met. It covers the files the record names (`protects:`, or the files it applies to), or single definitions (`file::name`), so new code beside held code is still allowed.
   - A naming convention in a kept rule ("the API returns snake_case") is held for new keys, only within the rule's own paths and the file types there.
   - You can overrule a rule for one message in plain words ("just this once", "override the payments rule").

**Secrets** (`redact.py`): everything the plugin keeps goes through a redaction filter, and a secret becomes `[secret]`. The filter covers:
- `.env` values with secret-looking names or random-looking values, whole or as any 12-character piece;
- vendor key patterns, JWTs, and passwords in URLs;
- `NAME=value` secrets;
- any long random token, in the plugin's own text.

A variable's *name* is kept. In your own `CLAUDE.md` lines, only real secrets are ever blanked.

**After compaction**, the active records are given to Claude again (capped), because scoped rules otherwise survive compaction only as a paraphrase.

## What it writes, and where

Everything stays inside your project. Nothing goes to Claude Code's plugin data folder or anywhere else on your machine.

| Path | What | In git? |
|---|---|---|
| `.claude/memory/<topic>.md` | The ledger: one record per memory, with front matter `kind`, `why`, `source`, `applies`, `until`, `status`, `broken`, `noted_at` (the commit it was made at). | Yes, so git is its history |
| `.claude/memory/history/<topic>.md` | Records a newer one replaced (marked `replaced by <id>`; the newer record says `replaces: history/<file>`) and records retired when their condition was met (marked `retired (...)`). Served nowhere. | Yes |
| `CLAUDE.md`, between `<!-- never-say-it-twice:start -->` and `<!-- never-say-it-twice:end -->` | The generated section: active records that apply everywhere or to a task. Your own lines outside the markers are only ever changed by Claude's visible Edit, when you correct them. | Yes |
| `.claude/rules/nsit-<topic>.md` | Generated rules for path-scoped records. | Yes |
| `.claude/never-say-it-twice/` | Working state and logs: the pending note for a message, recent commands for learning, break counts for your own CLAUDE.md rules, and logs of spotting and of every judgement. No message text is logged. It has its own `.gitignore`. | No |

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

None. The plugin makes no network calls and uses no API keys and no embeddings. Its hooks are local Python scripts that read and write files in your project and run `git` there (`config user.name`, `ls-files`, `log`, `branch`, `merge-base`, `rev-parse`, `grep`). The only model involved is the Claude you're already talking to.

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
